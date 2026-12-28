# Roll No: 2520030427 - RAPAKA RITHWIK
# Assigned Questions: Q38 and Q69

# Q38
requests_per_sec = 5000
cpu_time_ms = 2
total_cpu_ms = requests_per_sec * cpu_time_ms
cores = total_cpu_ms / 1000
print("=== Q38 Output ===")
print(f"Requests per second: {requests_per_sec}")
print(f"CPU time per request: {cpu_time_ms} ms")
print(f"Total CPU processing time per second: {total_cpu_ms} ms ({total_cpu_ms / 1000} seconds)")
print(f"Minimum fully utilized CPU cores required: {int(cores)}")

print()

# Q69
routers = 5
link_cost = 2
links = routers - 1
shortest_path_cost = links * link_cost
print("=== Q69 Output ===")
print(f"Number of routers in a line: {routers}")
print(f"Number of links: {links}")
print(f"Cost per link: {link_cost}")
print(f"Shortest path cost (first to last router): {shortest_path_cost}")
