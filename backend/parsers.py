import re
import glob
import os
from datetime import datetime
from models import db, LogEntry

LOG_PATTERN = re.compile(
    r'(?P<ip>\S+)\s+'
    r'\S+\s+'
    r'\S+\s+'
    r'\[(?P<time>[^\]]+)\]\s+'
    r'"(?P<method>\S+)\s+'
    r'(?P<url>\S+)\s+'
    r'\S+"\s+'
    r'(?P<status>\d+)\s+'
    r'(?P<size>\d+|-)\s*'
    r'(?:"(?P<referer>[^"]*)"\s*)?'
    r'(?:"(?P<useragent>[^"]*)")?'
)

def parse_apache_time(time_str):
    try:
        return datetime.strptime(time_str.split()[0], '%d/%b/%Y:%H:%M:%S')
    except:
        return datetime.utcnow()

def parse_log_file(filepath):
    entries = []
    
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                
                match = LOG_PATTERN.match(line)
                if match:
                    data = match.groupdict()
                    entry = LogEntry(
                        ip_address=data['ip'],
                        request_time=parse_apache_time(data['time']),
                        method=data['method'],
                        url=data['url'],
                        status_code=int(data['status']),
                        response_size=int(data['size']) if data['size'] != '-' else 0,
                        user_agent=data.get('useragent', ''),
                        raw_line=line
                    )
                    entries.append(entry)
    except Exception as e:
        print(f"Error parsing {filepath}: {e}")
    
    return entries

def parse_logs(directory, mask):
    pattern = os.path.join(directory, mask)
    files = glob.glob(pattern)
    
    total_entries = 0
    
    for filepath in sorted(files):
        entries = parse_log_file(filepath)
        if entries:
            db.session.bulk_save_objects(entries)
            db.session.commit()
            total_entries += len(entries)
            print(f"Parsed {filepath}: {len(entries)} entries")
    
    return total_entries