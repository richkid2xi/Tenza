

import time
import redis
from decouple import config

from django.http import HttpResponse
from django.conf import settings

from rest_framework.response import Response


def check_progressive_rate_limit(identifier:str, ip_address):

    r = redis.from_url(config("REDIS_URL"))
    
    now = time.time()
    
    # Keys for both the user and the IP to prevent distributed attacks
    user_key = f"limit:req:u:{identifier}_{ip_address}"
    penalty_key = f"penalty:req:u:{identifier}_{ip_address}"
    
    # 1. Check if the user is currently in a "Hard Lockout"
    lockout_status = r.get(f"lockout:{identifier}_{ip_address}")
    if lockout_status:
        return True, "Too many requests. Try again later."

    # 2. Sliding Window Check (5 requests per 5 minutes)
    window_seconds = 300
    max_requests = 5
    
    pipe = r.pipeline()
    pipe.zremrangebyscore(user_key, 0, now - window_seconds)
    pipe.zadd(user_key, {str(now): now})
    pipe.zcard(user_key)
    pipe.expire(user_key, window_seconds + 60)
    results = pipe.execute()
    
    request_count = results[2]

    # 3. Handle Violations
    if request_count > max_requests:
        # Increment the "Violation Counter"
        violations = r.incr(penalty_key)
        r.expire(penalty_key, 86400) # Keep history for 24 hours
        
        # Calculate Exponential Backoff (5m, 10m, 20m, 40m...)
        base_penalty = 300 # 5 minutes
        wait_time = base_penalty * (2 ** (violations - 1)) #type:ignore
        
        # Set the Hard Lockout
        r.setex(f"lockout:{identifier}_{ip_address}", int(wait_time), "locked")
        
        return True, f"Too many requests. Try again in {int(wait_time/60)} minutes."

    return False, None



def simple_lockout_response(request, credentials, *args, **kwargs):
    
    """
    Returns only a 429 status code with an empty body.
    """
    return HttpResponse({"error": "Too many requests"}, status=429)

import time

def tarpit_response( wait_time ):

    """
    Delays the response to frustrate automated scanners.
    not used now cos wasting server resources (holding connections open)
    move it to proxy or network layer
    """
    time.sleep(wait_time)
    return Response({"error": f"Too many requests. Try again in {int(wait_time/60)} minutes."}, status=429)

import random
from django.http import HttpResponse

def noisy_denial():

    """
    Randomize status codes & messages
    Confuses scraping heuristics
    """
    responses = [

        Response("Forbidden", status=403),
        Response("Not Found", status=404),
        Response("Invalid request", status=400),
        Response("Bad request", status=400),
        Response("Invalid Credentials", status=401)
    ]
    return random.choice(responses)

from django.http import HttpResponse


def fake_login_success(request):

    """
    Fake success / silent failure
    """
    return Response("Processing…", status=200)


def suspicion_score(request, method:str, path_count:int):

    """
    Calculate a lightweight suspicion score for an incoming HTTP request.
    A higher score indicates a higher likelihood that the request is
    automated or abusive.The score is based on inexpensive heuristics commonly associated with
    automated or malicious traffic (e.g. missing headers, abnormal HTTP
    methods, and unusual URL structure).
    
    :param request: http reequest
    :param method: http request method
    :type method: str
    :param path_count: number of paths in the http request
    :type path_count: int
    """
    score = 0
    if request.method == method.upper():
        score += 2
    if not request.META.get("HTTP_USER_AGENT"):
        score += 2
    if request.path.count("/") > path_count:
        score += 1
    if not request.META.get("HTTP_ACCEPT"):
        score += 1

    if request.META.get("HTTP_ACCEPT") == "*/*":
        score += 0 #change in prod

    if not request.META.get("HTTP_ACCEPT_LANGUAGE"):
        score += 0 #change in prod

    return int(score)
