---
id: about-satea-data-ai-projects
title: What machine learning and data projects has Satea AlMallouhi done? (fake news detection, data warehouse)
audience: everyone
category: about
screen: ""
ui_path: ""
route: ""
requires_login: false
keywords:
  [
    machine learning,
    ml,
    nlp,
    text classification,
    fake news detection,
    scikit-learn,
    nltk,
    tf-idf,
    svm,
    classifiers,
    accuracy,
    clef checkthat,
    data warehouse,
    data mart,
    star schema,
    oracle,
    sql,
    rollup,
    cube,
    business intelligence,
    data science,
  ]
related: [about-satea-lirmm, about-satea-projects-and-skills, about-satea-student-projects, tech-ai-assistant]
status: published
last_updated: 2026-12-02
---

# What machine learning and data projects has Satea AlMallouhi done? (fake news detection, data warehouse)

## What was Satea AlMallouhi's machine learning project?

During his Master's (2023 to 2024, University of Montpellier), Satea AlMallouhi worked in a team of
three on **fake news detection with machine learning**: predicting whether a news article is true or
false from its text. The data came from the **CLEF 2022 CheckThat! Lab** (fake news detection task):
articles collected from fact-checking websites such as PolitiFact and Snopes, labelled true, false,
mixed or other. The team worked on three classification tasks: true versus false; true or false versus
other; and the four classes together. The code is in Python, with scikit-learn, NLTK and Pandas, in
Google Colab notebooks. The subject is close to Satea's work at the LIRMM, which was also about
fact-checks.

Also asked as: Has Satea done machine learning? Does Satea know NLP? What was the fake news detection project?

## How did Satea AlMallouhi's team compare models in the fake news detection project?

Instead of training a single model, Satea AlMallouhi's team built a systematic benchmark:

- a configurable **text cleaning** function: regular expressions, NLTK tokenization, stop words from
  NLTK, spaCy and Gensim, Snowball stemming and WordNet lemmatization;
- articles with no text were removed, and missing titles were generated with a **summarization model**
  from Hugging Face Transformers (DistilBART);
- an 80/20 split between training and test data;
- **scikit-learn pipelines** with bag of words or TF-IDF, n-grams up to 3, with or without
  dimensionality reduction (TruncatedSVD);
- **7 classifiers**: Naive Bayes, logistic regression, linear SVM, decision tree, random forest,
  gradient boosting and k-nearest neighbours;
- all **31 combinations** of five preprocessing steps, each tested with several classifiers.

The results were exported to tables, then compared in charts (box plots, minimum, maximum and average).

Also asked as: Which models did Satea use? Does Satea know scikit-learn? How was the text prepared for the models? Did Satea use Hugging Face?

## What were the results of Satea AlMallouhi's fake news detection project?

In the fake news detection project, the best accuracy for **true versus false was 77.9%** (TF-IDF with a
linear SVM), against about 63% when always predicting the most frequent class. For the **four classes**,
the best accuracy was 66.2%, against about 45% for the most frequent class. The main lessons Satea
AlMallouhi drew:

- the choice of model changes the result far more than preprocessing (about 15 points versus 2);
- heavier preprocessing does not help: the lightest combination worked best, and stemming or
  lemmatization did not improve the results;
- dimensionality reduction (SVD) hurts linear models but tends to help random forests and gradient
  boosting;
- accuracy alone is misleading when the classes are unbalanced.

The evaluation used a single train and test split and accuracy only; cross-validation, the F1 score and
class rebalancing would be the next steps.

Also asked as: What accuracy did the fake news model reach? Which classifier worked best? What did Satea learn from the machine learning project?

## What was Satea AlMallouhi's data warehouse project?

During his Master's (November 2023 to January 2024, data warehouse and big data course), Satea AlMallouhi
designed in a team of four a **data warehouse for Apple Stores** in **Oracle**, with fictional test
data. The team first analysed the company's needs and chose two activities to track, then designed two
**data marts in star schemas**:

- **Sales**: a fact table at the level of each sale, with five dimensions (product, store, employee,
  customer, date) and the sale ID kept as a degenerate dimension; measures: prices before and after tax
  (additive) and the customer's rating (non-additive, averaged).
- **Stock**: a daily snapshot fact table with a semi-additive measure, the stock level (it can be summed
  over products or stores, not over days); the product condition and product type were merged into one
  small dimension.

The shared dimensions are Oracle views, and the date key is an integer for faster joins.

Also asked as: Does Satea know data warehousing? Has Satea designed a star schema? What is the Apple data warehouse project? What is a semi-additive measure?

## Which SQL and analytics work did Satea AlMallouhi do in the data warehouse project?

In the Apple Store data warehouse project, Satea AlMallouhi's team estimated the volume (about 80
million sales a year, so more than a billion rows since 2010, and more than 3 billion stock rows a year)
and implemented the warehouse in **Oracle**: rerunnable creation scripts in PL/SQL, CHECK constraints,
composite primary keys, foreign keys and a test dataset. The team wrote **12 analytical SQL queries**,
each answering a business question: revenue by store and year, sales by customer age group, revenue by
French department and rating, average stock during promotions, stock of new products by month. The
queries use subtotals and grand totals with **ROLLUP** and analysis across every combination of year,
store and product type with **CUBE**. The code is on GitHub: github.com/SateaMall/Apple-Data-WareHouse.

Also asked as: Does Satea know Oracle SQL? Has Satea used ROLLUP or CUBE? Can Satea write analytical queries?
