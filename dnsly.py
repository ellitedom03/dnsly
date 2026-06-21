#!/usr/bin/env python3
"""
DNSly — Quick DNS Record Checker
==================================
Query A, AAAA, MX, NS, TXT, CNAME, SOA records instantly.
Simple alternative to dig.

Author: HamdenTwins Digital | License: MIT | Version: 1.0.0
"""
import sys, argparse, socket

VERSION = "1.0.0"

RECORD_TYPES = ["A", "AAAA", "MX", "NS", "TXT", "CNAME", "SOA"]

def check_builtin(domain):
    """Basic A/AAAA lookup without dnspython."""
    records = {"A": [], "AAAA": []}
    try:
        for family, rtype in [(socket.AF_INET, "A"), (socket.AF_INET6, "AAAA")]:
            try:
                answers = socket.getaddrinfo(domain, None, family)
                for a in answers:
                    records[rtype].append(a[4][0])
            except:
                pass
    except Exception:
        pass
    return records

def check_dnspython(domain):
    """Full DNS query with dnspython."""
    try:
        import dns.resolver
    except ImportError:
        return None

    records = {}
    for rtype in RECORD_TYPES:
        try:
            answers = dns.resolver.resolve(domain, rtype, lifetime=5)
            records[rtype] = [r.to_text() for r in answers]
        except Exception:
            records[rtype] = []
    return records

def main():
    parser = argparse.ArgumentParser(description=f"DNSly v{VERSION} — Quick DNS checker")
    parser.add_argument("domain", help="Domain to query")
    parser.add_argument("--type", "-t", default="ALL", help="Record type (default: ALL)")
    args = parser.parse_args()

    domain = args.domain
    print(f"  DNSly v{VERSION} — {domain}")
    print(f"  {'─' * 45}")

    records = check_dnspython(domain)

    if records is None:
        print("  (install dnspython for full support: pip install dnspython)")
        records = check_builtin(domain)

    rtype_filter = args.type.upper()
    for rtype in RECORD_TYPES:
        if rtype_filter != "ALL" and rtype != rtype_filter:
            continue
        results = records.get(rtype, [])
        if results:
            for r in results[:5]:
                print(f"  {rtype:6s} {r[:100]}")
        elif rtype_filter != "ALL":
            print(f"  {rtype:6s} (no records)")

    print()

if __name__ == "__main__":
    main()