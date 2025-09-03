#Import packages
import pandas as pd
from datetime import date
import os

today = date.today()
pd.set_option('display.max_columns', None)

#declare file paths

partner_id_path = r"D:\Data eng\Data engineering\Codes\profit share\Partner_id_details.csv"
calculation_percentage_path = r"D:\Data eng\Data engineering\Codes\profit share\calculation_percentage.csv"
transactions_path = r"D:\Data eng\Data engineering\Codes\profit share\transactions.csv"

output_path = r"D:\Data eng\Data engineering\Codes\profit share\output"

#convert CSV to dataframe
pd1 = pd.read_csv(partner_id_path)
pd2 = pd.read_csv(calculation_percentage_path)
pd3 = pd.read_csv(transactions_path)

print("CSV converted to DF successfully")

#Merge the dataframes created
merged_df1 = pd3.merge(pd1,left_on='MID' , right_on='merchant_id' , how='inner' )

merged_df2 = merged_df1.merge(pd2,on='partner_id', how='left' )

print("DF merged successfully")

print(merged_df2.shape)

#filter the valid merchants transactions
filter_check1_df = merged_df2[
    merged_df2['expiration_date'].isna() &
    (merged_df2['activation_status'] == 'A')
]

#filter the valid financial transactions containing financial code as 1240 and 1440

filter_check2_df = filter_check1_df[filter_check1_df['transaction_code'].isin([1240,1740])]

# print(filter_check2_df.shape)

# print(filter_check2_df.columns)

filter_check2_df['transaction_date'] = filter_check2_df['transaction_date'].str[:10]
filter_check2_df['transaction_code'] = filter_check2_df['transaction_code'].astype(str).str.strip()

# --- Transactions (1240) ---
transactions_log = filter_check2_df[filter_check2_df['transaction_code'] == '1240'].copy()
transactions_log = transactions_log.rename(columns={'transaction_amount':'amount'})
transactions_log['fee_code'] = None
transactions_log['total_fee'] = None
transactions_log['transaction_type'] = 'transaction'  # optional

# --- Fees (1740) ---
fees_log = filter_check2_df[filter_check2_df['transaction_code'] == '1740'].copy()
fees_log = fees_log.rename(columns={'fee_amount':'amount'})
fees_log['transaction_type'] = 'fee'
fees_log['turnover_perc'] = None
fees_log['fee_perc'] = None
fees_log['total_turnover'] = None

# Concatenate transactions and fees
concat_df = pd.concat([transactions_log, fees_log], ignore_index=True)

# Sort so 1240 is followed by its 1740 fees
concat_df = concat_df.sort_values(
    by=['MID', 'merchant_region', 'transaction_date', 'transaction_type', 'fee_code'],
    ascending=[True, True, True, True, True]
)

# print(len(concat_df))

print("dataframe concatenated successfully")

concat_df['fee_code'] = concat_df['fee_code'].fillna('NA')

#Group by and calculate the fees and turnover percentage

summary_df = (
    concat_df
    .groupby([
        'MID','partner_id','merchant_region','transaction_date','transaction_type','transaction_code','fee_code'
    ])
    .agg(total_amount=('amount','sum'),turnover_perc=('turnover_perc', 'first'),fee_perc=('fee_perc', 'first'))
    .reset_index()
)
summary_df['fee_perc'] = summary_df['fee_perc'].bfill()

# print(len(summary_df))

print("Transactions are grouped by criteria ")

# Separate DataFrames for each transaction type
df_1240 = summary_df[summary_df['transaction_code'] == '1240'].copy()
df_1740 = summary_df[summary_df['transaction_code'] == '1740'].copy()

# Calculate the products
df_1240['turnover_result'] = round((df_1240['turnover_perc']/100) * df_1240['total_amount'],2)
df_1740['fee_result'] = round((df_1740['fee_perc']/100) * df_1740['total_amount'],4)

#Concat the final dataframe

df_result = pd.concat([df_1240, df_1740], ignore_index=True)

df_result = df_result.sort_values(
    by=['MID', 'merchant_region', 'transaction_date', 'transaction_type', 'fee_code'],
    ascending=[True, True, True, True, True]
)

print(df_result.shape)
# print(df_result)

#save the final dataframe into the output path

if not os.path.exists(output_path):
    os.makedirs(output_path,exist_ok=True)

file_path = os.path.join(output_path, "output_data.csv")

df_result.to_csv(file_path,index=False)

print("Output CSV written in the path - Successfully ")

####################################################################################################

