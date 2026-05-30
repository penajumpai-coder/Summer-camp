"""Generate data/medellin_summer_camps_2026.csv from researched real data.

This is the dataset that was collected (via web search) for Medellín, 2026,
and bundled as a runnable sample. Re-run it to regenerate the CSV:

    python scripts/seed_data.py

Notes on data quality: prices/dates are taken from organizers' public pages as
of mid-2026; several Colombian camps publish final pricing only weeks before
the mid-year (June–July) break, so some entries say "Contact for details".
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from medellin_camps.models import Camp  # noqa: E402
from medellin_camps.sheets import write_csv  # noqa: E402

CAMPS = [
    Camp(
        name="Vacaciones Creativas — Colegio San José de las Vegas",
        category="Multi-activity",
        description="Recreational vacation program with visual arts, sports and "
        "literary games, with children grouped by age in a safe, supervised setting.",
        age_range="4–12",
        location="Colegio San José de las Vegas, El Poblado, Medellín",
        dates_times="Jun 16 – Jul 3, 2026 · Mon–Fri 9:00 a.m.–3:00 p.m.",
        price="From COP $110,500/day; full 13-day season COP $1,245,000 "
        "(lunch & transport optional)",
        link="https://extension-sanjosevegas.com/vacaciones-creativas/",
        contact="Registration via the Unidad de Extensión website",
    ),
    Camp(
        name="Campamento de Verano «Nuevas Aventuras» — UPB",
        category="Sports",
        description="Sports-focused summer camp that develops analytical thinking, "
        "problem-solving and outdoor skills; includes snack and lunch.",
        age_range="11–13",
        location="Eco Campus Laureles (Bloque 24), Universidad Pontificia Bolivariana, Medellín",
        dates_times="Mid-year break · Mon–Fri 7:30 a.m.–4:30 p.m. (continuous)",
        price="Contact for details (sibling, referral & alumni discounts available)",
        link="https://www.upb.edu.co/es/formacion-continua/campamento-verano-nuevas-aventuras-experiencia",
        contact="+57 321 803 0094 / formacioncontinua@upb.edu.co",
    ),
    Camp(
        name="Mini Makers — Centro Colombo Americano",
        category="STEM",
        description="Bilingual recreational vacations using STEAM methodology: kids "
        "practice English while building and creating alongside local children.",
        age_range="7–12 (groups 8–10 and 10–12)",
        location="Centro, El Poblado, Belén and Envigado campuses, Medellín",
        dates_times="4-day intensive weeks during the June–July break",
        price="≈ COP $506,000 (general public; 2026 rates being finalized)",
        link="https://www.colombomedellin.edu.co/noticias/mini-makers/",
        contact="Centro Colombo Americano de Medellín",
    ),
    Camp(
        name="Kajuyalí Camp — Sede Kiribatí (Isla Fuerte)",
        category="Adventure",
        description="Multi-activity overnight adventure camp on a Caribbean island with "
        "water sports, a coral reef and white-sand beaches; 30+ years of experience.",
        age_range="7–17",
        location="Isla Fuerte, Córdoba (Caribbean coast); organized from Medellín",
        dates_times="2026 sessions: Jun 27–Jul 9 · Jun 29–Jul 11 · Jul 11–23 · "
        "Jul 13–25 · Jul 27–Aug 8",
        price="Contact for details (early-bird & sibling discounts)",
        link="https://camps.kajuyali.com/2026",
        contact="https://kajuyali.com/contacto-es_co/",
    ),
    Camp(
        name="Snapology Medellín — STEM & Robotics Camps",
        category="STEM",
        description="Hands-on STEAM, robotics, coding, movie-making and drone camps "
        "using LEGO® bricks and K'Nex® to spark creative, computational thinking.",
        age_range="≈ 5–14 (confirm by program)",
        location="Medellín, Envigado, Sabaneta, Itagüí, Bello and surrounding areas",
        dates_times="Multi-day summer camps and one-day workshops throughout the year",
        price="Contact for details",
        link="https://www.snapology.com/colombia-medellin/camps/",
        contact="Snapology of Medellín",
    ),
    Camp(
        name="Vacaciones Recreativas de Mitad de Año — Universidad de Medellín",
        category="Multi-activity",
        description="Arts, crafts and sports, plus a «De la huerta a nuestra mesa» "
        "home-garden track for younger kids (ages 5–10).",
        age_range="4–12",
        location="Universidad de Medellín campus, Belén, Medellín",
        dates_times="Jun 13–17, 2026",
        price="COP $134,000 (registration)",
        link="https://udemedellin.edu.co/vacaciones-de-mitad-de-ano-para-los-mas-pequenos/",
        contact="Register by Jun 8 · zcano@udemedellin.edu.co",
    ),
    Camp(
        name="Camp Vacaciones — Growth Kids",
        category="Wellbeing",
        description="Creative, emotionally meaningful camp: crafts, movement games, "
        "mindfulness, simple cooking, outings and social-emotional skill games.",
        age_range="5–10",
        location="Medellín",
        dates_times="Three weekly sessions in Jun–Jul, mornings ~8:00 a.m.–1:00 p.m. "
        "(confirm 2026 dates)",
        price="Contact for details",
        link="https://www.growthkids.co/",
        contact="Growth Kids (growthkids.co)",
    ),
    Camp(
        name="Curso de Vacaciones (Natación) — Piscina Gimnasio Moderno",
        category="Sports",
        description="Vacation swimming course for children, run at the Gimnasio Moderno pool.",
        age_range="4–12",
        location="Gimnasio Moderno (pool), Medellín",
        dates_times="Jun 29 – Aug 6, 2026",
        price="Contact for details",
        link="https://gimnasiomoderno.edu.co/servicios/piscina/cursos-vacacionales/",
        contact="Gimnasio Moderno — Piscina",
    ),
    Camp(
        name="Campamento de Inmersión en Inglés — YMCA Colombia",
        category="Language",
        description="Week-long English-immersion camps using experiential education in "
        "non-conventional spaces; day-camp and overnight (YCAMP) options; includes "
        "bilingual leaders, meals, insurance and a participation certificate.",
        age_range="8–13 (teens 14–17 via YTAC)",
        location="YMCA camp sites in Colombia (incl. coffee region); national program",
        dates_times="One-week sessions during the June–July break",
        price="Contact for details",
        link="https://ymcacolombia.org/en/campamento-en-ingles-para-ninos-y-jovenes/",
        contact="YMCA Colombia",
    ),
    Camp(
        name="Campamentos de Verano — EF Education First",
        category="Language",
        description="International summer language camps abroad for youth, combining "
        "language classes with cultural activities and excursions.",
        age_range="Teens / youth (confirm by program)",
        location="International destinations (booked from Colombia)",
        dates_times="Summer 2026 sessions",
        price="Contact for details",
        link="https://www.ef.com.co/pg/campamentos-verano/",
        contact="EF Colombia",
    ),
]


def main() -> None:
    out = Path(__file__).resolve().parent.parent / "data" / "medellin_summer_camps_2026.csv"
    result = write_csv(CAMPS, str(out))
    print(f"Wrote {result.rows_written} camps to {result.location}")


if __name__ == "__main__":
    main()
