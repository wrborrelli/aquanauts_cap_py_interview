import numpy as np
from datetime import datetime

# Station Name,Measurement Timestamp,Air Temperature,Wet Bulb Temperature,Humidity,Rain Intensity,Interval Rain,Total Rain,Precipitation Type,
# Wind Direction,Wind Speed,Maximum Wind Speed,Barometric Pressure,Solar Radiation,Heading,Battery Life,Measurement Timestamp Label,Measurement ID

def process_csv(reader, writer):
    # skip the header row
    next(reader,None)
    # read in rows and otf process 
    line_count = 1 
    station_hash = {}
    first_dump = True
    dump_header = 'Station Name,Date,Min Temp,Max Temp,First Temp,Last Temp\n'
    for row in reader:
        line_count += 1
        # get id for updating hash
        try:
            sid, time_info, airt, normal_date = pull_data(row)
        except:
           continue
        if sid in station_hash.keys():
            # probably want to check if it's the next day, means wipe current hash
            if (time_info[1] == station_hash[sid]['cyear']) and (time_info[0] == station_hash[sid]['cday']):
                # if it's same day, try to update data 
                # check is current temp is higher or lower
                if float(station_hash[sid]['high']) > float(airt):
                    station_hash[sid]['high'] = airt
                else:
                    None
                if float(station_hash[sid]['low']) > float(airt):
                    station_hash[sid]['low'] = airt
                else:
                    None
                # check if time is earlier or later
                if time_24_to_hr(time_info[2]) > time_24_to_hr(station_hash[sid]['ctime']):
                    station_hash[sid]['end'] = airt
                else:
                    None
                if time_24_to_hr(time_info[2]) < time_24_to_hr(station_hash[sid]['ctime']):
                    station_hash[sid]['start'] = airt
                else:
                    None
            else: # if it's a different day
                # need to reset hash, create dump output, and dump
                if first_dump:
                    writer.write( dump_header )
                    first_dump = False
                else:
                    None
                cdump = []
                cdump.append(sid+',')
                selected_values = [station_hash[sid].get(key, None) for key in np.array(list(station_hash[sid].keys()))[[7,3,2,0,1]]]
                for i in selected_values:
                    cdump.append(i+',')
                cdump.append('\n')
                writer.write( ''.join(cdump) )
                # now reset
                station_hash[sid] = {'start':airt, 'end':airt, 'high':airt, 'low':airt, 'cyear':time_info[1], 'cday':time_info[0], 'ctime':time_info[2], 'ndate':normal_date}
        else:
            # if it doesn't exist, need to make data entries
            station_hash[sid] = {'start':airt, 'end':airt, 'high':airt, 'low':airt, 'cyear':time_info[1], 'cday':time_info[0], 'ctime':time_info[2], 'ndate':normal_date}
        
    writer.write(f"Saw {line_count} lines\n")

def pull_data(row):
    sr = row.split(',')
    if len(sr) < 2:
        raise ValueError("Malformed input!")
    else:
        None

    sid = sr[0]
    f_time = datetime.strptime(sr[1], '%m/%d/%Y %I:%M:%S %p')
    time_24 = f_time.strftime('%j | %Y | %H:%M:%S').split('|')
    normal_date = sr[1].split()[0]
    # are the columns right? is air temp really 2?
    # id string, time in hours (24 hr float), air temp string, date in normal format string
    return sid, time_24, sr[2], normal_date

def time_24_to_hr(time_24hr):
    hr,m,s = np.array(str(time_24hr).split(':')).astype('float')
    return hr+m/60+s/3600

