import os
import re
import json
import pandas as pd
from pypdf import PdfReader
from langextract import extract  # ✅ Correct import

# --- PDF to text ---
def pdf_to_text(pdf_path):
    """Convert PDF to text"""
    reader = PdfReader(pdf_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    return text


# --- Extract contract information using LangExtract ---
def extract_contract_info(text):
    """Extract structured contract info using LangExtract"""
    schema = {
        "Academy_Name": "",
        "DfE_Number": "",
        "MAT_Name": "",
        "Document_Type": "",
        "Access_Contact_Name": "",
        "Access_Contact_Email": "",
        "Customer_Contact_Name": "",
        "Customer_Contact_Email": "",
        "Start_Date": "",
        "Permitted_Users": "",
        "Implementation": [],
        "Products": [
            {"Product_Name": "", "Price_Per_Unit": "", "No_of_Units": "", "Annual_SaaS_Fee": ""}
        ],
        "Annual_SaaS_Fee": "",
        "Customer_Success_Plan_Level": "",
        "Customer_Success_Plan_Fees": "",
        "Total_Annual_Fee": "",
        "Has_Product": False
    }

    try:
        extracted = extract(text, schema)
        return extracted
    except Exception as e:
        print(f"⚠️ LangExtract failed: {e}")
        return schema


# --- Clean data for CSV ---
def clean_data_for_csv(data):
    """Standardize and clean up data before saving"""
    # 1️⃣ Trust handling
    if data.get("Academy_Name") and "trust" in data["Academy_Name"].lower():
        data["MAT_Name"] = data["Academy_Name"]
        data["Academy_Name"] = "N/A"

    # 2️⃣ Standardize Document_Type
    if data.get("Document_Type"):
        data["Document_Type"] = data["Document_Type"].strip().lower().capitalize()
    else:
        data["Document_Type"] = "N/A"

    # 3️⃣ Merge Access_Contact_Email → Access_Contact_Info
    access_raw = data.get("Access_Contact_Email", "")
    if "@" in access_raw:
        data["Access_Contact_Info"] = access_raw.strip()
    elif re.search(r"\b(?:\+?\d{1,3}[\s\-]?)?(?:\(?\d{2,4}\)?[\s\-]?)?\d{6,10}\b", access_raw):
        data["Access_Contact_Info"] = access_raw.strip()
    else:
        data["Access_Contact_Info"] = "N/A"
    data.pop("Access_Contact_Email", None)

    # 4️⃣ Merge Customer_Contact_Email → Customer_Contact_Info
    cust_raw = data.get("Customer_Contact_Email", "")
    if "@" in cust_raw:
        data["Customer_Contact_Info"] = cust_raw.strip()
    elif re.search(r"\b(?:\+?\d{1,3}[\s\-]?)?(?:\(?\d{2,4}\)?[\s\-]?)?\d{6,10}\b", cust_raw):
        data["Customer_Contact_Info"] = cust_raw.strip()
    else:
        data["Customer_Contact_Info"] = "N/A"
    data.pop("Customer_Contact_Email", None)

    # 5️⃣ Convert Has_Product → Y/N
    data["Has_Product"] = "Y" if data.get("Has_Product") else "N"

    # Replace blanks with N/A
    for k, v in data.items():
        if v in [None, "", []]:
            data[k] = "N/A"

    return data


# --- Main ---
if __name__ == "__main__":
    input_folder = "data/raw/"
    output_folder = "data/processed/"
    os.makedirs(output_folder, exist_ok=True)

    pdf_files = [f for f in os.listdir(input_folder) if f.lower().endswith(".pdf")]
    all_results = []

    if not pdf_files:
        print("⚠️ No PDF files found in data/raw/. Please add some contracts.")
    else:
        print(f"📄 Found {len(pdf_files)} PDF(s):\n")

        for i, filename in enumerate(pdf_files, 1):
            pdf_path = os.path.join(input_folder, filename)
            print(f"({i}/{len(pdf_files)}) Extracting {filename}...")

            try:
                text = pdf_to_text(pdf_path)
                result = extract_contract_info(text)
                result["Source_File"] = filename

                if "Has_Product" not in result:
                    result["Has_Product"] = bool(result.get("Products", []))

                # Save JSON
                json_output = os.path.join(output_folder, filename.replace(".pdf", "_output.json"))
                with open(json_output, "w", encoding="utf-8") as f:
                    json.dump(result, f, indent=4)

                cleaned = clean_data_for_csv(result)
                all_results.append(cleaned)

                print(f"✅ Saved extracted data to {json_output}\n")

            except Exception as e:
                print(f"❌ Error processing {filename}: {e}")

        # Combine all into CSV
        if all_results:
            csv_path = os.path.join(output_folder, "all_contracts.csv")
            df = pd.DataFrame(all_results)

            # Flatten lists
            df["Products"] = df["Products"].apply(
                lambda x: "; ".join(
                    [f"{p['Product_Name']} (x{p['No_of_Units']})" for p in x]
                )
                if isinstance(x, list)
                else "N/A"
            )
            df["Implementation"] = df["Implementation"].apply(
                lambda x: "; ".join(x) if isinstance(x, list) else "N/A"
            )

            # Replace blanks
            df = df.fillna("N/A")

            # Reorder columns
            cols = df.columns.tolist()
            if "Source_File" in cols and "Academy_Name" in cols:
                cols.insert(cols.index("Academy_Name"), cols.pop(cols.index("Source_File")))
            if "Has_Product" in cols and "Start_Date" in cols:
                cols.insert(cols.index("Start_Date"), cols.pop(cols.index("Has_Product")))
            if "Customer_Contact_Info" in cols and "Customer_Contact_Name" in cols:
                cols.insert(
                    cols.index("Customer_Contact_Name") + 1,
                    cols.pop(cols.index("Customer_Contact_Info"))
                )
            if "Access_Contact_Info" in cols and "Access_Contact_Name" in cols:
                cols.insert(
                    cols.index("Access_Contact_Name") + 1,
                    cols.pop(cols.index("Access_Contact_Info"))
                )

            df = df[cols]

            # Save CSV
            try:
                df.to_csv(csv_path, index=False)
                print(f"📊 Combined CSV saved to: {csv_path}\n")
            except PermissionError:
                alt_path = csv_path.replace(".csv", "_new.csv")
                df.to_csv(alt_path, index=False)
                print(f"⚠️ Could not overwrite CSV. Saved as: {alt_path}\n")

        print("🎉 All PDFs processed and combined successfully!")
