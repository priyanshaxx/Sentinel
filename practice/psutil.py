from psutil import net_io_counters
import psutil

##### PSUTIL basic features
#1. cpu structure
logical_cores=psutil.cpu_count()
physical_cores=psutil.cpu_count(logical=False)

print(logical_cores)
print(physical_cores)

#2. cpu usage
cpu_usage=psutil.cpu_percent(interval=1)
print(cpu_usage)

#3. memory
memory=psutil.virtual_memory()
total_memory=round(memory.total/(1024**3),2)
memory_percent=memory.percent

print(total_memory)
print(memory_percent)

#4. disk
disk=psutil.disk_usage("C:")
disk_usage=disk.percent
full_space=round(disk.total/(1024**3),2)

print(disk_usage)
print(full_space)


#5. battery
battery=psutil.sensors_battery()
percent=battery.percent
print(battery.power_plugged)

print(percent)

#6. network statistics
net=psutil.net_io_counters()
print(net)

##bandwidth=data per second; cumulative bytes=sum of total data transferred