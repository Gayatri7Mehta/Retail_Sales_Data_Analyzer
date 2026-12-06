from os import read

f=open('C:\\Road_to_Rewamp\\Retail Sales Data Analyzer\\customers.csv')
#print(f.read())
k=f.read()
s=k.splitlines()
print(s)
print("There are total",len(s)-1,"customers")