import csv

with open('customers.csv', 'r') as file:
    rows = list(csv.DictReader(file))

    
#Adding records to file  
rows.append({
    "customer_id": "C009",
    "customer_name": "",
    "city": "Dehradun",
})
rows.append({
    "customer_id": "C001",
    "customer_name": "Rahul",
    "city": "Delhi",
})


#printing total customers
print("Total Customers",len(rows))

#displaying customer dataset
'''for row in rows:
        print(row)
        '''
#displaying missing information
for row in rows:
        if not row["customer_name"].strip():
         print(f"Missing customer name for ID: {row['customer_id']}")

# Identify exact duplicate rows
seen_rows = set()
duplicate_rows = []

for row in rows:
    row_key = tuple(row.items())
    if row_key in seen_rows:
        duplicate_rows.append(row)
    else:
        seen_rows.add(row_key)

print("\nExact duplicate rows found:", len(duplicate_rows))
for dup in duplicate_rows:
    print(dup)