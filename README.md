# Simplex-Algorithm-Linear-Programming

A Python desktop application that solves and visualizes Linear Programming problems step-by-step using the Primal Simplex Algorithm.

# Simplex Algorithm Visualizer

This is a desktop application built in Python that helps you solve and visualize Linear Programming problems using the Primal Simplex Algorithm. 

It was originally created as a university project for the Operations Research course at the Faculty of Applied Sciences (National University of Science and Technology Politehnica Bucharest). 

## Features

* Step-by-step solving: You can see exactly how the Simplex table changes at every single step, which makes it great for learning.
* Minimization and Maximization: The tool handles both types of problems automatically.
* Exact math: It uses fractions instead of decimals under the hood, so you never have to worry about rounding errors.
* Clear pivot tracking: It highlights the exact row and column being used for the pivot, showing you which variable enters the basis and which one leaves.
* Automatic checks: Once it reaches the end, it calculates and verifies the final answer to make sure it is correct.
* Clean design: It uses a dark mode interface built with Tkinter that is easy on the eyes and simple to navigate.

## What is Linear Programming used for in real life?

The Simplex algorithm was introduced by George Dantzig in 1947, and it is a core tool for making the best possible decisions when you have limited resources. Here is how people use it today:

1. Production planning: Factories use it to decide exactly how many items of each type to make so they can get the highest profit, while working with limited materials, machines, and time.
2. Mixing and recipes: Companies in the food and chemical industries use it to find the cheapest way to mix ingredients while still meeting strict health and quality standards.
3. Transport and delivery: It helps find the best routes to send packages from warehouses to stores, saving time and fuel.
4. Money management: Financial experts use these models to build investment portfolios that give the most money back without taking too much risk.

## How to run the project

You will need Python 3 installed on your computer. You do not need to install any extra packages because this project only uses standard Python libraries (tkinter, fractions, and copy).

To start the app, open your terminal or command prompt, go to the folder where you saved the files, and run:

```bash
python simplex_visualizer.py
