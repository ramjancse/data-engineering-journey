# Module 7 – My City Report

**My mobile number's last digit:** 4  
**City intentionally left out:** Barishal

## Project Overview

This project analyzes delivered orders using Pandas. It filters orders based on my assigned digit, cleans the data, converts timestamps to Dhaka time, and merges orders with customer and city information to calculate monthly and manager-wise revenue.

## Duplicate City Policy

I chose to stop the process with a clear error message when duplicate city entries are found. Each city should have only one manager entry, and duplicates can multiply matching orders during a merge and incorrectly increase revenue. This validation helps protect the accuracy of the report. However, this policy may need reconsideration if a city legitimately has multiple managers or shared management responsibilities.

## AI Usage Note

I asked AI for help understanding the assignment, writing and debugging Pandas code, and interpreting the experiment results. Some initial suggestions did not match my actual project paths and Python environment, so I adjusted them to work with my Windows virtual environment and project structure. I am still learning how duplicate keys affect merge results and how timezone conversion can shift orders between months.