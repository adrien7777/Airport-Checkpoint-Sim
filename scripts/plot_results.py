import os, psycopg
import matplotlib.pyplot as plt

with psycopg.connect(

    dbname=os.environ["DB_NAME"],
    user=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"],
    host="localhost"

) as conn:

    rows = conn.execute(
        "SELECT scenario, mean_total FROM runs WHERE seed BETWEEN 1 AND 20"
    ).fetchall()

normal = [wait for scenario, wait in rows if scenario == "normal"]
experimental = [wait for scenario, wait in rows if scenario == "experimental"]

plt.boxplot([normal, experimental], tick_labels=["Normal", "Experimental"])
plt.ylabel("Mean total time per run(s)")
plt.title("Normal vs experimental lanes, 20 runs each")
plt.savefig("results/scenario_comparison.png", dpi=150, bbox_inches="tight")