# FIIT
# NAME: Dominik Jurkas
# ID: 127776

import random
import tkinter as tk
import math
import time

# Nastavenie rozsahu pre súradnice
X_MIN, X_MAX = -5000, 5000
Y_MIN, Y_MAX = -5000, 5000

# Rozmery okna
CANVAS_SIZE = 600  # Rozmery plátna v pixeloch
SCALE_FACTOR = CANVAS_SIZE / (X_MAX - X_MIN)  # Faktor pre škálovanie súradníc do okna

# Počet bodov
INITIAL_POINTS_COUNT = 20
ADDITIONAL_POINTS_COUNT = 40000
INITIAL_K_CLUSTERS = 10  # Počet počiatočných klastrov pre kmeans


def generate_random_color():
    """Generuje náhodnú farbu v hex formáte."""
    return "#{:06x}".format(random.randint(0, 0xFFFFFF))


def generate_unique_points(num_points, x_min, x_max, y_min, y_max):
    """Generuje unikátne náhodné body v danom rozsahu."""
    points = set()
    while len(points) < num_points:
        x = random.randint(x_min, x_max)
        y = random.randint(y_min, y_max)
        points.add((x, y))
    return list(points)


def calculate_distance(p1, p2):
    """Vypočíta Euklidovu vzdialenosť medzi dvoma bodmi."""
    return math.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)


def initialize_centroids(points, k):
    """Inicializuje centroidy náhodným výberom bodov."""
    return random.sample(points, k)


def assign_points_to_clusters(points, centroids):
    """Priradí každý bod k najbližšiemu centroidu."""
    clusters = [[] for _ in centroids]
    for point in points:
        distances = [calculate_distance(point, centroid) for centroid in centroids]
        closest = distances.index(min(distances))
        clusters[closest].append(point)
    return clusters


def update_centroids(clusters):
    """Aktualizuje centroidy na základe priemeru bodov v klastri."""
    new_centroids = []
    for cluster in clusters:
        if cluster:
            avg_x = sum(p[0] for p in cluster) / len(cluster)
            avg_y = sum(p[1] for p in cluster) / len(cluster)
            new_centroids.append((avg_x, avg_y))
        else:
            new_centroids.append((0, 0))
    return new_centroids


def update_medoids(clusters):
    """Aktualizuje medoidy na základe minimálnej sumy vzdialeností v klastri."""
    new_medoids = []
    for cluster in clusters:
        if cluster:
            # Pre každý bod v klastri spočítaj sumu vzdialeností od ostatných bodov
            medoid = min(cluster, key=lambda m: sum(calculate_distance(m, point) for point in cluster))
            new_medoids.append(medoid)
        else:
            new_medoids.append((0, 0))  # Prázdne klastry nemajú medoid
    return new_medoids


def evaluate_clusters(clusters, centroids, threshold=500):
    """Vyhodnotí úspešnosť zhlukovania podľa priemernej vzdialenosti."""
    success = True
    for i, cluster in enumerate(clusters):
        if cluster:
            avg_distance = sum(calculate_distance(point, centroids[i]) for point in cluster) / len(cluster)
            print(f"Priemerná vzdialenosť klastru {i} od centroidu/medoidu: {avg_distance:.2f}")
            if avg_distance > threshold:
                print(f"Klaster {i} nevyhovuje! Priemerná vzdialenosť: {avg_distance:.2f}")
                success = False
        else:
            print(f"Klaster {i} je prázdny.")
    return success


def add_new_centroid(points, centroids):
    """Pridá nový centroid na základe maximálnej vzdialenosti."""
    max_distance = 0
    new_centroid = None
    for point in points:
        distances = [calculate_distance(point, centroid) for centroid in centroids]
        min_distance = min(distances)
        if min_distance > max_distance:
            max_distance = min_distance
            new_centroid = point
    return new_centroid


def dynamic_k_means(points, initial_k, max_k, method, threshold=500, max_iterations=1000, cluster_colors=None):
    """Dynamický k-means algoritmus s možnosťou pridávania klastrov."""
    centroids = initialize_centroids(points, initial_k)
    iteration_without_success = 0  # Počet iterácií bez úspechu

    for iteration in range(max_iterations):
        clusters = assign_points_to_clusters(points, centroids)

        # Aktualizácia podľa zvoleného spôsobu (centroid alebo medoid)
        if method == "centroid":
            centroids = update_centroids(clusters)
        elif method == "medoid":
            centroids = update_medoids(clusters)

        # Vyhodnotenie úspešnosti po každej iterácii
        if evaluate_clusters(clusters, centroids, threshold):
            print(f"Úspešné zhlukovanie s k={len(centroids)}")
            return clusters, centroids

        # Po 10 iteráciách, ak nie je úspešné zhlukovanie, pridáme nový klaster
        iteration_without_success += 1
        if iteration_without_success >= 10 and len(centroids) < max_k:
            print(f"Po 10 iteráciách pridávame nový klaster. Aktuálny počet klastrov: {len(centroids)}")
            new_centroid = add_new_centroid(points, centroids)
            if new_centroid:
                centroids.append(new_centroid)
                cluster_colors.append(generate_random_color())  # Pridáme novú farbu pre nový klaster
            iteration_without_success = 0  # Resetujeme počet neúspešných iterácií

    print(f"Nedosiahli sme úspešné zhlukovanie s maximálnym počtom klastrov k={len(centroids)}")
    return clusters, centroids


def calculate_centroid(cluster):
    """Vypočíta centroid klastru."""
    avg_x = sum(point[0] for point in cluster) / len(cluster)
    avg_y = sum(point[1] for point in cluster) / len(cluster)
    return (avg_x, avg_y)


def average_distance(cluster, centroid):
    """Vypočíta priemernú vzdialenosť bodov v klastri od centroidu."""
    return sum(calculate_distance(point, centroid) for point in cluster) / len(cluster)


def k_means_split(cluster, k=2):
    """Rozdelí klaster pomocou k-means s k=2."""
    centroids = initialize_centroids(cluster, k)
    for _ in range(100):  # Maximálny počet iterácií pre split
        new_clusters = assign_points_to_clusters(cluster, centroids)
        new_centroids = update_centroids(new_clusters)
        if new_centroids == centroids:
            break
        centroids = new_centroids
    return new_clusters, centroids


def divisive_clustering(points, initial_k, max_k, threshold=500, max_iterations=1000):
    """Implementuje divízne zhlukovanie."""
    clusters = [points.copy()]
    centroids = [calculate_centroid(points)]
    cluster_colors = [generate_random_color()]

    for iteration in range(max_iterations):
        if len(clusters) >= max_k:
            print("Dosiahnutý maximálny počet klastrov.")
            break

        # Nájdeme klaster s najväčšou priemernou vzdialenosťou
        avg_distances = [average_distance(cluster, centroids[i]) for i, cluster in enumerate(clusters)]
        cluster_to_split = avg_distances.index(max(avg_distances))

        # Skontrolujeme, či najväčšia priemerná vzdialenosť prekračuje prah
        if avg_distances[cluster_to_split] < threshold:
            print("Všetky klastre majú priemernú vzdialenosť pod thresholdom.")
            break  # Už žiadny klaster neprekračuje prah

        print(f"Rozdeľujem klaster {cluster_to_split} s priemernou vzdialenosťou {avg_distances[cluster_to_split]:.2f}")

        # Rozdelíme tento klaster pomocou k-means s k=2
        split_clusters, split_centroids = k_means_split(clusters[cluster_to_split], 2)

        # Odstránime pôvodný klaster a pridáme nové
        del clusters[cluster_to_split]
        del centroids[cluster_to_split]
        del cluster_colors[cluster_to_split]

        clusters.extend(split_clusters)
        centroids.extend(split_centroids)
        cluster_colors.extend([generate_random_color() for _ in split_clusters])

    # Vyhodnotenie úspešnosti po dokončení zhlukovania
    final_avg_distances = [average_distance(cluster, centroids[i]) for i, cluster in enumerate(clusters)]
    success = all(dist <= threshold for dist in final_avg_distances)

    return clusters, centroids, cluster_colors, success


def generate_additional_points(initial_points, num_points, offset_range=(-100, 100)):
    """Generuje ďalšie body s posunom od počiatočných bodov."""
    points = set(initial_points)
    while len(points) < num_points + len(initial_points):
        base_point = random.choice(list(points))
        x_offset = random.randint(offset_range[0], offset_range[1])
        y_offset = random.randint(offset_range[0], offset_range[1])
        new_x = max(min(base_point[0] + x_offset, X_MAX), X_MIN)
        new_y = max(min(base_point[1] + y_offset, Y_MAX), Y_MIN)
        points.add((new_x, new_y))
    return list(points)


def draw_clusters(canvas, clusters, cluster_colors, centroids):
    """Vykreslí klastre a centroidy na plátno."""
    for i, cluster in enumerate(clusters):
        color = cluster_colors[i % len(cluster_colors)]
        for point in cluster:
            scaled_x = (point[0] - X_MIN) * SCALE_FACTOR
            scaled_y = (point[1] - Y_MIN) * SCALE_FACTOR
            canvas.create_oval(scaled_x - 1, scaled_y - 1, scaled_x + 1, scaled_y + 1, fill=color, outline=color)
    for centroid in centroids:
        scaled_x = (centroid[0] - X_MIN) * SCALE_FACTOR
        scaled_y = (centroid[1] - Y_MIN) * SCALE_FACTOR
        canvas.create_oval(scaled_x - 5, scaled_y - 5, scaled_x + 5, scaled_y + 5, outline="black")


def main():
    # Začiatok merania času
    start_time = time.time()

    # Generovanie náhodných bodov
    initial_points = generate_unique_points(INITIAL_POINTS_COUNT, X_MIN, X_MAX, Y_MIN, Y_MAX)
    all_points = generate_additional_points(initial_points, ADDITIONAL_POINTS_COUNT)

    # Výber metódy zhlukovania
    method = input("Vyberte metódu (centroid/medoid/divizne): ").strip().lower()
    if method not in ["centroid", "medoid", "divizne"]:
        print("Neplatná metóda! Skúste ešte raz.")
        method = input("Vyberte metódu (centroid/medoid/divizne): ").strip().lower()
    if method not in ["centroid", "medoid", "divizne"]:
        print("Neplatná metóda! Používam centroid")
        method = "centroid"
    # Inicializácia tkinter okna
    root = tk.Tk()
    root.title("Dynamic K-means clustering")

    # Vytvorenie plátna pre kreslenie bodov
    canvas = tk.Canvas(root, width=CANVAS_SIZE, height=CANVAS_SIZE, bg="white")
    canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    # Generovanie náhodných farieb pre každý zhluk
    cluster_colors = [generate_random_color() for _ in range(INITIAL_K_CLUSTERS)]

    # Aplikácia zvolenej metódy zhlukovania
    if method in ["centroid", "medoid"]:
        algorithm_start_time = time.time()
        clusters, centroids = dynamic_k_means(
            all_points,
            initial_k=INITIAL_K_CLUSTERS,
            max_k=20,
            method=method,
            threshold=500,
            max_iterations=1000,
            cluster_colors=cluster_colors
        )
        success = evaluate_clusters(clusters, centroids, threshold=500)
        if success:
            print(f"Zhlukovanie bolo úspešné s {len(clusters)} klastrami.")
        else:
            print(f"Zhlukovanie nebolo úplne úspešné s {len(clusters)} klastrami.")
    elif method == "divizne":
        algorithm_start_time = time.time()
        clusters, centroids, cluster_colors, success = divisive_clustering(
            all_points,
            initial_k=1,
            max_k=20,
            threshold=500,
            max_iterations=1000
        )
        if success:
            print(f"Divizné zhlukovanie bolo úspešné s {len(clusters)} klastrami.")
        else:
            print(f"Divizné zhlukovanie nebolo úplne úspešné. Dosiahnutý počet klastrov: {len(clusters)}.")

    algorithm_end_time = time.time()
    algorithm_elapsed_time = algorithm_end_time - algorithm_start_time
    print(f"Algoritmus zhlukovania bežal {algorithm_elapsed_time:.2f} sekúnd.")

    # Vykreslenie finálnych klastrov po dokončení iterácií
    draw_clusters(canvas, clusters, cluster_colors, centroids)

    # Spustenie tkinter okna
    root.mainloop()

    # Koniec merania času
    end_time = time.time()
    elapsed_time = end_time - start_time
    print(f"Celkový čas programu: {elapsed_time:.2f} sekúnd.")


if __name__ == "__main__":
    main()
