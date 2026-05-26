import argparse
import json
import sys
import time

from .client import AugurClient


def main():
    p = argparse.ArgumentParser(prog="augur-agent", description="Augur SOC hub agent client")
    sub = p.add_subparsers(dest="cmd")

    reg = sub.add_parser("register", help="Register this agent with the hub")
    reg.add_argument("--name", required=True)
    reg.add_argument("--type", required=True, dest="agent_type")
    reg.add_argument("--version", default="")
    reg.add_argument("--hostname", default="")

    hb = sub.add_parser("heartbeat", help="Send a heartbeat")
    hb.add_argument("--agent-id", required=True)

    push = sub.add_parser("push", help="Push an event to the hub")
    push.add_argument("--agent-id", required=True)
    push.add_argument("--event-type", required=True)
    push.add_argument("--severity", required=True, choices=["low", "medium", "high", "critical"])
    push.add_argument("--source", required=True)
    push.add_argument("--title", default="")
    push.add_argument("--payload", default="{}")
    push.add_argument("--tags", default="")

    run = sub.add_parser("run", help="Register + start heartbeat loop")
    run.add_argument("--name", required=True)
    run.add_argument("--type", required=True, dest="agent_type")
    run.add_argument("--version", default="")
    run.add_argument("--interval", type=int, default=30)

    args = p.parse_args()
    client = AugurClient()

    if args.cmd == "register":
        data = client.register(name=args.name, agent_type=args.agent_type, version=args.version, hostname=args.hostname)
        print(json.dumps(data, indent=2))

    elif args.cmd == "heartbeat":
        client.agent_id = args.agent_id
        data = client.heartbeat()
        print(json.dumps(data, indent=2))

    elif args.cmd == "push":
        client.agent_id = args.agent_id
        payload = json.loads(args.payload) if args.payload else {}
        tags = [t.strip() for t in args.tags.split(",") if t.strip()] if args.tags else []
        data = client.push_event(event_type=args.event_type, severity=args.severity, source=args.source, title=args.title, payload=payload, tags=tags)
        print(json.dumps(data, indent=2))

    elif args.cmd == "run":
        data = client.register(name=args.name, agent_type=args.agent_type, version=args.version)
        print(f"Registered: {data.get('id', 'unknown')}")
        client.heartbeat_interval = args.interval
        client.start_heartbeat()
        print(f"Heartbeat started (every {args.interval}s). Ctrl+C to stop.")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nStopped.")

    else:
        p.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
