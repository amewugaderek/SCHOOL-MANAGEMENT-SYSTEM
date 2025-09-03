# **Financial Module – School Management System**

---
This module manages all financial aspects related to student billing, 
including fees setup, fee structures, student-specific charges, and payments.
---

 


## Entities and Relationships
The financial module consists of several entities that interact with each other to provide a comprehensive financial management system. Below is a summary of the key entities and their relationships:
## Categories
The financial module is divided into several categories, each representing a different aspect of the financial system. Below are the main categories and their respective entities:
| Field          | Type       | Description                                       |
|----------------|------------|---------------------------------------------------|
| `id`           | `int`      | Unique identifier for the fee type                |
| `name`         | `str`      | grade level group (e.g pre-school)                |
| `gradeLevel` | `int`      | Foreign key to `GradeLevel`                      |
| `description`  | `str`      | Optional description of the fee category          |




### 1. **FeeType**
Defines various fee categories like **Admission**, **Tuition**, **Bus**, etc.

| Field          | Type       | Description                                       |
|----------------|------------|---------------------------------------------------|
| `id`           | `int`      | Unique identifier for the fee type                |
| `name`         | `str`      | Name of the fee type                              |
| `description`  | `str`      | Optional description of the fee category          |
| `is_recurring` | `bool`     | Indicates whether this fee recurs every term/year |
| `created_at`   | `datetime` | Timestamp of creation                             |
| `updated_at`   | `datetime` | Timestamp of last update                          |

---

### 2. **FeeStructure**
Defines the **amounts** for each `FeeType` for a specific academic year.

| Field              | Type       | Description                   |
|--------------------|------------|-------------------------------|
| `id`               | `int`      | Unique identifier             |
| `fee_type_id`      | `int`      | Foreign key to `FeeType`      |
| `category`         | int        | Foreign level `categories`    |
| `academic_year_id` | `int`      | Foreign key to `AcademicYear` |
| `academic_term_id` | `int`      | Foreign key to `AcademicTerm` |
| `created_at`       | `datetime` | Timestamp of creation         |
| `updated_at`       | `datetime` | Timestamp of last update      |
---

### 3. **StudentFee** _(You can add this if it’s not yet included)_
Links individual students to specific `FeeStructure` entries and tracks payment status.

| Field              | Type       | Description                       |
|--------------------|------------|-----------------------------------|
| `id`               | `int`      | Unique identifier                 |
| `student_id`       | `int`      | Foreign key to `Student`          |
| `fee_structure_id` | `int`      | Foreign key to `FeeStructure`     |
| `amount_due`       | `decimal`  | Amount assigned                   |
| `amount_paid`      | `decimal`  | Total amount paid so far          |
| `status`           | `str`      | e.g. `Pending`, `Paid`, `Partial` |
| `created_at`       | `datetime` | Timestamp of creation             |
| `updated_at`       | `datetime` | Timestamp of last update          |

---

### 4. **Payment**
Captures each **payment transaction** made by students.

| Field            | Type       | Description                                   |
|------------------|------------|-----------------------------------------------|
| `id`             | `int`      | Unique identifier for the payment             |
| `student_id`     | `int`      | Foreign key to `Student`                      |
| `amount`         | `decimal`  | Amount paid                                   |
| `payment_method` | `str`      | e.g., `Cash`, `Bank Transfer`, `Mobile Money` |
| `payment_date`   | `datetime` | Date the payment was made                     |
| `created_at`     | `datetime` | Timestamp of creation                         |
| `updated_at`     | `datetime` | Timestamp of last update                      |
