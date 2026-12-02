---
id: about-satea-lirmm
title: What did Satea AlMallouhi build at the LIRMM (CNRS)? The fake news statistical observatory
audience: everyone
category: about
screen: ""
ui_path: ""
route: ""
requires_login: false
keywords:
  [
    lirmm,
    cnrs,
    research,
    laboratory,
    gesis,
    claimskg,
    knowledge graph,
    fake news,
    fact-checking,
    observatory,
    sparql,
    redis,
    flask,
    pandas,
    angular,
    data pipeline,
    data quality,
    search engine,
    internship,
  ]
related: [about-satea-background, about-satea-data-ai-projects, about-satea-projects-and-skills]
status: published
last_updated: 2026-12-02
---

# What did Satea AlMallouhi build at the LIRMM (CNRS)? The fake news statistical observatory

## What did Satea AlMallouhi do at the LIRMM?

Satea AlMallouhi was a **full-stack developer in supervised research at the LIRMM** (the Montpellier
laboratory of computer science, robotics and microelectronics, run by the CNRS and the University of
Montpellier) **from January to June 2024 (six months)**. He built a **web tool for the statistical
analysis of fake news** coming from 15 fact-checking sources, in a French-German collaboration with the
GESIS institute (Leibniz Institute for the Social Sciences). Satea designed and developed the tool with
an agile method up to its deployment, wrote its documentation and proposed functional and technical
improvements in weekly meetings. The tool is online at data.gesis.org/claimskg/statistical_observatory/
and its code is on GitHub: github.com/SateaMall/ClaimsKG-Statistical-Repository.
Technologies: Python, Flask, SPARQL, Pandas, Redis, Angular, REST APIs, Git.

Also asked as: Did Satea do research? What did Satea build at the LIRMM? What was the fake news project? What is the LIRMM? What is GESIS?

## What is the fake news statistical observatory and who uses it?

The fake news statistical observatory built by Satea AlMallouhi at the LIRMM turns the research data of
a PhD student into a tool that anyone can use online. It is based on **ClaimsKG**, a knowledge graph of
fact-checks collected from fact-checking websites. Its users are researchers, including sociologists,
who follow how false information spreads on sensitive topics. The observatory offers interactive
charts, a CSV export of the data and a search engine with an advanced search. It covers about **74,000
fact-checks** from 15 sources and is deployed by the GESIS institute.

Also asked as: What does the observatory show? Who is the fake news tool for? What is ClaimsKG?

## How did Satea AlMallouhi build the data pipeline of the fake news observatory?

Satea AlMallouhi built the whole data chain of the observatory, step by step:

1. He queries the ClaimsKG knowledge graph in **SPARQL**, with a paginated client and a **Redis** cache,
   because of the volume of data (about 74,000 fact-checks).
2. He filters the raw data, which comes from web scraping, and discards wrong or badly formatted entries.
3. He transforms the data with **Pandas** into pre-computed CSV files when the server starts.
4. He exposes the data through **REST APIs in Flask**.
5. These APIs feed the interactive charts, the CSV export and the search engine, with a front end in
   **Angular**.

Satea did not know SPARQL before this project and learned it for it.

Also asked as: How does the observatory get its data? Does Satea know SPARQL? Why did Satea use Redis?

## What was the main technical challenge at the LIRMM, and how did Satea AlMallouhi solve it?

The main challenge for Satea AlMallouhi at the LIRMM was **data quality**: the fact-checks come from web
scraping and are often incomplete, for example fact-checks without a source. With the PhD student,
Satea chose not to correct the knowledge graph, which is regenerated regularly, nor the CSV files, and to
put the filters in the APIs, depending on the use: a fact-check without a source is kept in the
statistics, but left out of the charts that compare sources. Satea also noticed that users needed a more
flexible way to explore the data and proposed an **advanced search**, which the team adopted. The
challenge was to make it powerful while keeping it simple to use; Satea worked on the search algorithms
in Python.

Also asked as: What was difficult in the LIRMM project? How did Satea handle missing data? What is the advanced search?

## How did the LIRMM project start and how did Satea AlMallouhi continue it?

The fake news observatory started as Satea AlMallouhi's **master's research project** (TER, first year
of the Master's). Satea proposed new features and convinced his supervisor to develop them during a
two-month internship. The tool was then deployed by the German GESIS institute, and Satea **kept
working on it as a volunteer** after the project ended, because he cared about its social impact. The
collaboration with GESIS ran in English, with weekly meetings, which taught Satea to adapt the tool to
the researchers' needs and to document it.

Also asked as: Was the LIRMM job an internship? Did Satea keep working on the observatory? Is the fake news tool still online?
