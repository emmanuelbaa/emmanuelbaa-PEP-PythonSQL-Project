import csv
import os
import sqlite3

# Resolve the resources folder relative to this file, so paths work
# no matter what directory the script is run from.
_RESOURCES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'resources')

# Connect to the SQLite in-memory database
conn = sqlite3.connect(':memory:')

# A cursor object to execute SQL commands
cursor = conn.cursor()


def main():

    # users table
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (
                        userId INTEGER PRIMARY KEY,
                        firstName TEXT,
                        lastName TEXT
                      )'''
                   )

    # callLogs table (with FK to users table)
    cursor.execute('''CREATE TABLE IF NOT EXISTS callLogs (
        callId INTEGER PRIMARY KEY,
        phoneNumber TEXT,
        startTime INTEGER,
        endTime INTEGER,
        direction TEXT,
        userId INTEGER,
        FOREIGN KEY (userId) REFERENCES users(userId)
    )''')

    # You will implement these methods below. They just print TO-DO messages for now.
    load_and_clean_users(os.path.join(_RESOURCES_DIR, 'users.csv'))
    load_and_clean_call_logs(os.path.join(_RESOURCES_DIR, 'callLogs.csv'))
    write_user_analytics(os.path.join(_RESOURCES_DIR, 'userAnalytics.csv'))
    write_ordered_calls(os.path.join(_RESOURCES_DIR, 'orderedCalls.csv'))

    # Helper method that prints the contents of the users and callLogs tables. Uncomment to see data.
    # select_from_users_and_call_logs()

    # Close the cursor and connection. main function ends here.
    cursor.close()
    conn.close()


# TODO: Implement the following 4 functions. The functions must pass the unit tests to complete the project.


# This function will load the users.csv file into the users table, discarding any records with incomplete data
def load_and_clean_users(file_path):
  

    with open(file_path, "r") as f:
        data = csv.reader(f)
        # skip the heading row
        skip_header_row = next(data, None)
       
    # loop through the stored data and if any row has a column 2 or has an empty column do not include it 
        for row in data:
            
            # userId is auto-assigned, so a valid row has exactly 2 fields,
            # none of them empty or whitespace-only
            if len(row) != 2 or not all(field.strip() for field in row):
                continue
            # insert the the correct or cleaned  data into the users table
            cursor.execute("INSERT INTO users(firstName, lastName) VALUES (?,?)", row)
        
        
            
    conn.commit()


# This function will load the callLogs.csv file into the callLogs table, discarding any records with incomplete data
def load_and_clean_call_logs(file_path):

    
    with open(file_path, "r") as f:
        data = csv.reader(f)
        skip_header_row = next(data, next)

        for row in data:
            # callId is auto-assigned, so a valid row has exactly 5 fields,
            # none of them empty or whitespace-only
            if len(row) !=5 or not all(field.strip() for field in row):
                continue
            cursor.execute("INSERT INTO callLogs(phoneNumber, startTime, endTime, direction, userId) VALUES(?, ?, ?, ?, ?)", row)

        view = cursor.execute("SELECT * FROM callLogs").fetchall()
        print(view)

    conn.commit()


# This function will write analytics data to testUserAnalytics.csv - average call time, and number of calls per user.
# You must save records consisting of each userId, avgDuration, and numCalls
# example: 1,105.0,4 - where 1 is the userId, 105.0 is the avgDuration, and 4 is the numCalls.
def write_user_analytics(csv_file_path):
    #"columns" holds the wanted columns from the callLogs table.
    columns = cursor.execute("SELECT userId, startTime, endTime FROM callLogs").fetchall()

    total_duration = {}
    num_calls = {}

#loop through the columns stored in the columns variable and get the "userId", start time and endtime
    for user_id, start_time, end_time in columns:
        
        duration = end_time - start_time
      
        total_duration[user_id] = total_duration.get(user_id, 0) + duration
   
        num_calls[user_id]  = num_calls.get(user_id, 0) + 1

    with open(csv_file_path, "w", newline="") as f:
        write_data = csv.writer(f)
        write_data.writerow(["userId", "avgDuration", "numCalls"]) 
        for user_id in sorted(num_calls):
            average_calls = total_duration[user_id] / num_calls[user_id]
            write_data.writerow([user_id, average_calls, num_calls[user_id]])


    


# This function will write the callLogs ordered by userId, then start time.
# Then, write the ordered callLogs to orderedCalls.csv
def write_ordered_calls(csv_file_path):

    all_callLogs = cursor.execute("SELECT * FROM callLogs ORDER BY userId, startTime").fetchall()

     
    with open(csv_file_path, "w", newline="") as data:
        write_callLogs = csv.writer(data)
        write_callLogs.writerow(["callId", "phoneNumber", "startTime", "endTime", "direction", "userId"])
        write_callLogs.writerows(all_callLogs)
    



# No need to touch the functions below!------------------------------------------

# This function is for debugs/validation - uncomment the function invocation in main() to see the data in the database.
def select_from_users_and_call_logs():

    print()
    print("PRINTING DATA FROM USERS")
    print("-------------------------")

    # Select and print users data
    cursor.execute('''SELECT * FROM users''')
    for row in cursor:
        print(row)

    # new line
    print()
    print("PRINTING DATA FROM CALLLOGS")
    print("-------------------------")

    # Select and print callLogs data
    cursor.execute('''SELECT * FROM callLogs''')
    for row in cursor:
        print(row)


def return_cursor():
    return cursor


if __name__ == '__main__':
    main()