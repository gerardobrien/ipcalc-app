
import json
import ipaddress

def calc(cidr: str, mode: str | None, value):
    net = ipaddress.ip_network(cidr, strict=True)
    info = {
        "network": str(net),
        "version": net.version,
        "total_addresses": net.num_addresses,
    }

    if net.version == 4:
        info.update({
            "netmask": str(net.netmask),
            "wildcard": str(ipaddress.IPv4Address(int(net.hostmask))),
            "broadcast": str(net.broadcast_address),
        })
        if net.prefixlen <= 30:
            hosts = max(net.num_addresses - 2, 0)
            first = str(list(net.hosts())[0]) if hosts > 0 else str(net.network_address)
            last = str(list(net.hosts())[-1]) if hosts > 0 else str(net.broadcast_address)
        else:
            # /31 or /32 edge cases
            hosts = net.num_addresses
            first = str(net.network_address)
            last = str(net.broadcast_address if hasattr(net, "broadcast_address") else net.network_address)
        info.update({"hosts": hosts, "first": first, "last": last})

    subnets = []
    if mode == "prefix" and value is not None:
        new_prefix = int(value)
        for sn in net.subnets(new_prefix=new_prefix):
            subnets.append({"cidr": str(sn), "size": sn.num_addresses})
    elif mode == "count" and value is not None:
        target = int(value)
        new_prefix = net.prefixlen
        count = 1
        while count < target and new_prefix < (128 if net.version == 6 else 32):
            new_prefix += 1
            count *= 2
        for i, sn in enumerate(net.subnets(new_prefix=new_prefix)):
            if i >= target:
                break
            subnets.append({"cidr": str(sn), "size": sn.num_addresses})
    elif mode == "hosts" and value is not None:
        if net.version == 6:
            raise ValueError("hosts mode is IPv4-oriented")
        needed = int(value)
        needed = needed + 2 if needed > 2 else needed
        # find smallest prefix with capacity >= needed
        new_prefix = 32
        for p in range(net.prefixlen, 33):
            size = 2 ** (32 - p)
            if size >= needed:
                new_prefix = p
                break
        for sn in net.subnets(new_prefix=new_prefix):
            subnets.append({"cidr": str(sn), "size": sn.num_addresses})
    return info, subnets

def lambda_handler(event, _ctx):
    try:
        body = json.loads(event.get("body") or "{}")
        cidr = body.get("cidr")
        mode = body.get("split_by")  # "prefix" | "count" | "hosts"
        value = body.get("value")

        if not cidr:
            return resp(400, {"error": "cidr is required"})

        info, subs = calc(cidr, mode, value)
        return resp(200, {"info": info, "subnets": subs})
    except Exception as e:
        return resp(400, {"error": str(e)})

def resp(code, body):
    return {
        "statusCode": code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "Content-Type",
            "Access-Control-Allow-Methods": "OPTIONS,POST"
        },
        "body": json.dumps(body),
    }
