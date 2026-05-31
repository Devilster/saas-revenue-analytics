import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

print(">>> TEST RUN START <<<")
print("Pandas version:", pd.__version__)
print("Current dir:", os.getcwd())
try:
    print("Files in data:", os.listdir("data"))
except Exception as e:
    print("Error listing data:", e)
print(">>> TEST RUN END <<<")
