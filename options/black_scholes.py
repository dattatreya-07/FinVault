"""
options/black_scholes.py — Black-Scholes model + Greeks
"""
import math
from scipy.stats import norm   # scipy included via pip

def _d1(S, K, T, r, sigma):
    if T <= 0 or sigma <= 0:
        return 0.0
    return (math.log(S / K) + (r + 0.5 * sigma**2) * T) / (sigma * math.sqrt(T))

def _d2(S, K, T, r, sigma):
    return _d1(S, K, T, r, sigma) - sigma * math.sqrt(T)

def call_price(S, K, T, r, sigma):
    if T <= 0:
        return max(S - K, 0)
    d1, d2 = _d1(S,K,T,r,sigma), _d2(S,K,T,r,sigma)
    return S * norm.cdf(d1) - K * math.exp(-r * T) * norm.cdf(d2)

def put_price(S, K, T, r, sigma):
    if T <= 0:
        return max(K - S, 0)
    d1, d2 = _d1(S,K,T,r,sigma), _d2(S,K,T,r,sigma)
    return K * math.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1)

def greeks(S, K, T, r, sigma, option_type="call"):
    if T <= 0 or sigma <= 0:
        return {"delta":0,"gamma":0,"theta":0,"vega":0,"rho":0}
    d1_val = _d1(S, K, T, r, sigma)
    d2_val = _d2(S, K, T, r, sigma)
    pdf_d1 = norm.pdf(d1_val)
    if option_type == "call":
        delta = norm.cdf(d1_val)
        rho   = K * T * math.exp(-r * T) * norm.cdf(d2_val) / 100
    else:
        delta = norm.cdf(d1_val) - 1
        rho   = -K * T * math.exp(-r * T) * norm.cdf(-d2_val) / 100

    gamma = pdf_d1 / (S * sigma * math.sqrt(T))
    vega  = S * pdf_d1 * math.sqrt(T) / 100
    if option_type == "call":
        theta = (-(S * pdf_d1 * sigma) / (2 * math.sqrt(T))
                 - r * K * math.exp(-r * T) * norm.cdf(d2_val)) / 365
    else:
        theta = (-(S * pdf_d1 * sigma) / (2 * math.sqrt(T))
                 + r * K * math.exp(-r * T) * norm.cdf(-d2_val)) / 365

    return {
        "delta": round(delta, 4),
        "gamma": round(gamma, 6),
        "theta": round(theta, 4),
        "vega":  round(vega, 4),
        "rho":   round(rho, 4),
    }
