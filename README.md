# Credit Risk Modelling

Predicts which borrowers will not repay a loan, and shows what that means in money.
Built on **215,845 real loans** worth **$2.7 billion**.

**Start here:** [Credit_Risk_Model.ipynb](Credit_Risk_Model.ipynb) shows every step with charts.

## Contents

- [Results](#results)
- [The problem](#the-problem)
- [Dataset](#dataset)
- [Workflow](#workflow)
- [Models compared](#models-compared)
- [From risk to money](#from-risk-to-money)
- [How to run](#how-to-run)
- [Limits](#limits)

## Results

Tested on **71,953 newer loans** that the model had never seen:

| Question | Result |
|---|---|
| Does it separate risky borrowers from safe ones? | The riskiest fifth defaulted **3.7 times** as often as the safest fifth |
| Are the predicted losses right? | Expected **$58.8 million**, actual **$58.5 million** |
| What if the lender rejects the riskiest 20%? | **37%** of default losses avoided, but profit falls from $88.6 million to $75.8 million |
| How good is the ranking? | ROC-AUC **0.65**, the same as the lender's own interest rate |

![Predicted and actual default rates](images/risk_bands.png)

**Main finding:** rejecting risky borrowers cuts losses but also cuts profit, because most of them do repay and pay higher interest.
The riskiest band earns $7.2 per $100 lent, compared with about $10 for the others. So the lender should look at **price and loan
size**, not only at approval.

![Profit by risk band](images/profit.png)

## The problem

A lender can make two mistakes:

- **Approve someone who does not repay:** it loses most of the money still owed.
- **Reject someone who would have repaid:** it loses the interest it could have earned.

A good credit risk model estimates the chance of default, so the lender can balance the two.

## Dataset

Public loan data from **Lending Club**, a US online lender, collected in
[LendingClubData](https://github.com/kuhnrl30/LendingClubData). `prepare_data.py` shows how the file here was made.

| | |
|---|---|
| Loans | 215,845 three-year loans given between January 2012 and June 2014 |
| Result known for | All of them, because they had all ended |
| Default rate | 12.9% |

**Who defaults more?** People with lower incomes and people who recently opened many credit accounts:

![Who defaults](images/who_defaults.png)

## Workflow

```mermaid
flowchart TD
    A[215,845 finished loans] --> B[Keep only what was known when the borrower applied]
    B --> C[Create 10 features]
    C --> D[Split by time: train on older loans, test on newer ones]
    D --> E[Compare 3 models]
    E --> F[Predict each borrower's probability of default]
    F --> G[Check predictions against what happened]
    G --> H[Expected loss = PD x LGD x EAD]
    H --> I[Compare approval policies by losses and profit]
```

| Step | Why |
|---|---|
| Leave out payment and recovery columns | They are only known after the loan ends, so using them would be cheating (data leakage) |
| Leave out the interest rate | The lender already set it using its own view of the risk |
| Split by time | A real model is trained on the past and used on the future |
| Compare predicted and actual default rates | Money decisions need the probabilities to be right, not just the ranking |

## Models compared

| Model | ROC-AUC (validation) |
|---|---|
| **Logistic Regression** | **0.654** |
| XGBoost | 0.653 |
| Random Forest | 0.652 |

**Logistic Regression was chosen.** The scores are almost the same, and it is the easiest to explain, which matters when a person
is refused a loan.

![What drives risk](images/drivers.png)

## From risk to money

**Expected loss = PD x LGD x EAD**

| Term | Meaning | Value here |
|---|---|---|
| PD | Chance that the borrower stops paying | From the model, different for each person |
| EAD | How much they still owe when they stop | 58% of the loan on average |
| LGD | Share of that amount never recovered | 90% |

What happens with different approval policies on the test loans:

| Policy | Loans approved | Default rate | Default losses avoided | Profit | Profit per $100 lent |
|---|---|---|---|---|---|
| Approve everyone | 100% | 13.2% | 0% | $88.6m | $9.69 |
| Reject riskiest 10% | 88% | 11.6% | 21% | $83.0m | $10.08 |
| Reject riskiest 20% | 78% | 10.5% | 37% | $75.8m | $10.31 |
| Reject riskiest 30% | 68% | 9.8% | 48% | $67.2m | $10.34 |

The cut-offs were set on earlier loans, so the share approved is not exactly 90%, 80% or 70%.

## How to run

You need Python 3.11, 3.12 or 3.13. The data is included.

```bash
pip install -r requirements.txt
jupyter notebook Credit_Risk_Model.ipynb
```

It takes less than a minute to run.

## Limits

- The data only has people who were **approved**. We do not know how rejected applicants would have behaved.
- The loans are from a growing economy. Defaults and losses could be much higher in a recession.
- Profit ignores the lender's own costs, such as staff and the cost of borrowing money.
- A ROC-AUC of 0.65 is modest. Many defaults come from events nobody can predict, such as losing a job.
