13 mayo 2026 — Primer ladrillo del refactor:
- Creada Opcion como @dataclass con `contenido: str` y `es_correcta: bool`.
- to_latex() devuelve el cuerpo envuelto en \correcta{} si la opción es correcta.
- Tests verdes con pytest.
- Decisión de diseño: Opcion es responsable de renderizar su propio LaTeX (encapsulación).