RoadSafe | Lawrence C. Resomadero
SYNTHETIC DEMONSTRATION DATA ONLY. Not collected from Rosario, PNP or DPWH.
350 accidents, 80 defects, 20 road sections. Accident dates 2023–2025.
Coordinates x_m and y_m are fictional local Cartesian meters, NOT latitude/longitude and must not be plotted on a real map. Use a schematic scatter plot for prototype DBSCAN (e.g. eps 150–250 meters, min_samples 5; tune and evaluate).
section_id joins all tables. nearby_active_defect_id links to road_defects.csv only when a simulated defect is within 100 m, inspected by the accident date and not yet repaired. Blank means no qualifying simulated match, not proof of an undamaged road. Blank repair_date means no simulated repair recorded. reported_factor is independent simulated information, not a verified cause. Accident concentrations were intentionally simulated for testing; not evidence of a relationship.
For real deployment replace x_m/y_m with verified GPS coordinates projected to an appropriate metric CRS, obtain dated road inspections and accident records, and consider traffic exposure. Do not present synthetic results as local findings.
