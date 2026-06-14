# Dynamic Clustering Visualizer

A Python implementation and visualization of three clustering approaches for a large, synthetically generated two-dimensional dataset:

- dynamic K-means using centroids,
- dynamic K-means using medoids,
- divisive hierarchical clustering.

The application generates 40,020 unique points, groups them into clusters, evaluates the average distance of each cluster from its representative point, measures execution time, and displays the final result in a Tkinter window.

The project was created as a university assignment at the Faculty of Informatics and Information Technologies, Slovak University of Technology in Bratislava.

## Features

- Generation of 20 initial random points
- Generation of 40,000 additional points through bounded coordinate offsets
- Coordinate space from `-5000` to `5000` on both axes
- Three selectable clustering methods
- Dynamic creation of additional clusters
- Euclidean-distance-based assignment
- Cluster-quality evaluation using a configurable distance threshold
- Execution-time measurement
- Tkinter visualization with a unique color for each cluster
- Visual marking of centroids or medoids

## Repository structure

```text
.
├── 127776_Jurkas_ui2.py
├── Jurkas_Dokumentacia_ui2b.pdf
└── README.md
```

| File | Description |
| --- | --- |
| `127776_Jurkas_ui2.py` | Main clustering and visualization program |
| `Jurkas_Dokumentacia_ui2b.pdf` | Slovak-language project documentation |
| `README.md` | Repository documentation |

## Dataset generation

The program first creates 20 unique random points within the following coordinate range:

```text
X: -5000 to 5000
Y: -5000 to 5000
```

It then generates another 40,000 unique points. Each new point is created by selecting an existing point and applying a random offset from `-100` to `100` on both axes.

This iterative generation process produces a non-uniform dataset containing locally concentrated groups of points.

## Implemented algorithms

### 1. Dynamic K-means with centroids

The centroid variant starts with 10 randomly selected representative points.

For every iteration:

1. each point is assigned to its nearest centroid,
2. each centroid is recalculated as the arithmetic mean of the points in its cluster,
3. the average point-to-centroid distance is evaluated,
4. a new centroid is added when the quality criterion is not satisfied after 10 iterations.

The newly added centroid is not selected randomly. The program chooses the point whose distance from its nearest existing centroid is the greatest. This places the new centroid in an insufficiently represented area of the dataset.

The number of clusters can grow from 10 to a configured maximum of 20.

### 2. Dynamic K-means with medoids

The medoid variant follows the same assignment and dynamic-cluster process, but each cluster is represented by an existing data point.

A medoid is selected as the point that minimizes the sum of distances to all other points in the same cluster.

Compared with centroids, medoids are less sensitive to outliers because the representative is always a real point from the dataset. The implementation is substantially more computationally expensive because it compares every candidate medoid with every point in its cluster.

### 3. Divisive clustering

Divisive clustering begins with a single cluster containing the complete dataset.

The algorithm repeatedly:

1. calculates the average distance of every cluster from its centroid,
2. selects the cluster with the largest average distance,
3. splits that cluster into two subclusters using K-means with `k = 2`,
4. replaces the original cluster with the two newly created clusters.

The process stops when:

- every cluster has an average distance below the configured threshold, or
- the maximum number of clusters is reached.

## Cluster evaluation

A cluster is considered acceptable when the average Euclidean distance of its points from its centroid or medoid does not exceed:

```python
threshold = 500
```

The program prints the average distance for every cluster and reports whether the final clustering satisfies the criterion.

The Euclidean distance between points `p1` and `p2` is calculated as:

```text
sqrt((x1 - x2)^2 + (y1 - y2)^2)
```

## Requirements

- Python 3.8 or newer
- Tkinter

The implementation uses only Python standard-library modules:

- `random`
- `tkinter`
- `math`
- `time`

Tkinter is included with most Windows and macOS Python distributions.

On Debian or Ubuntu, it may need to be installed separately:

```bash
sudo apt update
sudo apt install python3-tk
```

## Running the application

Run the program from the repository directory:

```bash
python 127776_Jurkas_ui2.py
```

Select one of the supported methods when prompted:

```text
Vyberte metódu (centroid/medoid/divizne):
```

Available values:

| Input | Algorithm |
| --- | --- |
| `centroid` | Dynamic K-means using centroids |
| `medoid` | Dynamic K-means using medoids |
| `divizne` | Divisive hierarchical clustering |

Example:

```text
Vyberte metódu (centroid/medoid/divizne): centroid
```

When an invalid value is entered twice, the program defaults to the centroid method.

## Output

The terminal output includes:

- the average distance of each cluster,
- notifications when a new cluster is added,
- the final number of clusters,
- whether the threshold criterion was satisfied,
- clustering execution time,
- total program execution time after the visualization window is closed.

After clustering is complete, a `600 × 600` Tkinter window displays the result.

- Every cluster uses a randomly generated color.
- Individual points are rendered as small colored circles.
- Centroids or medoids are rendered as larger circles with a black outline.

## Configuration

The main parameters are defined near the beginning of the source file:

```python
X_MIN, X_MAX = -5000, 5000
Y_MIN, Y_MAX = -5000, 5000

CANVAS_SIZE = 600

INITIAL_POINTS_COUNT = 20
ADDITIONAL_POINTS_COUNT = 40000
INITIAL_K_CLUSTERS = 10
```

The clustering functions additionally use:

```python
max_k = 20
threshold = 500
max_iterations = 1000
```

Reducing `ADDITIONAL_POINTS_COUNT` is recommended when testing the medoid implementation.

## Complexity considerations

Let:

- `n` be the number of points,
- `k` be the number of clusters,
- `i` be the number of iterations.

### Centroid method

Assigning all points to their nearest centroid requires approximately:

```text
O(i × n × k)
```

Centroid recalculation is linear in the number of points.

### Medoid method

For a cluster containing `m` points, the current medoid update checks the distance between every pair of points:

```text
O(m²)
```

Across all iterations, this becomes the dominant cost and can make the method very slow for a dataset containing 40,020 points.

### Divisive method

Every split evaluates a cluster, performs repeated K-means assignments with `k = 2`, and recalculates centroids. Its practical cost depends on the number and size of the clusters being split.

## Documented example results

The accompanying report records one experimental run with the following results:

| Method | Clusters | Recorded clustering time |
| --- | ---: | ---: |
| Centroid | 19 | 0.92 s |
| Medoid | 15 | 78.33 s |
| Divisive | 14 | 0.10 s |

These values are not deterministic. The program uses random point generation and random initial representatives, so the number of clusters and execution time can differ between runs and computers.

## Known limitations

- No random seed is configured, so experiments are not directly reproducible.
- The dataset cannot currently be loaded from an external file.
- The number of points and algorithm parameters must be changed in the source code.
- The medoid implementation has quadratic cost within each cluster and does not scale efficiently.
- Empty clusters are represented by `(0, 0)` instead of being reinitialized from the dataset.
- The dynamic K-means implementation does not stop explicitly when centroid positions converge; it stops when the quality threshold is satisfied or the iteration limit is reached.
- The `initial_k` argument of the divisive-clustering function is not used.
- Rendering more than 40,000 individual Tkinter objects can be slow.
- Exact results vary because colors, points, initial centroids, and initial medoids are random.
- The interface is controlled through the terminal rather than through GUI controls.

## Possible improvements

- Add command-line arguments for dataset size, threshold, initial `k`, and maximum `k`.
- Add a fixed random seed for reproducible comparisons.
- Export benchmark results to CSV or JSON.
- Load datasets from external files.
- Add convergence-based termination.
- Reinitialize empty clusters using distant data points.
- Use NumPy for vectorized distance calculations.
- Replace the exhaustive medoid calculation with a scalable approximation.
- Add zooming, filtering, and interactive algorithm selection to the GUI.
- Compare all methods automatically on the same generated dataset.
- Save the final visualization as an image.

## Documentation

Detailed Slovak-language documentation is available in:

[`Jurkas_Dokumentacia_ui2b.pdf`](Jurkas_Dokumentacia_ui2b.pdf)

## Author

**Dominik Jurkas**

Faculty of Informatics and Information Technologies  
Slovak University of Technology in Bratislava
