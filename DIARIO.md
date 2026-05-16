13 mayo 2026 — Primer ladrillo del refactor:
- Creada Opcion como @dataclass con `contenido: str` y `es_correcta: bool`.
- to_latex() devuelve el cuerpo envuelto en \correcta{} si la opción es correcta.
- Tests verdes con pytest.
- Decisión de diseño: Opcion es responsable de renderizar su propio LaTeX (encapsulación).

15 mayo 2026 — Cerrado modelo de dominio:
- Opcion como dataclass con to_latex() que aplica el wrap \correcta{}.
- Pregunta como dataclass con dos modos de renderizado (lista, grid).
- Decisión clave: el wrap de llaves {} para los argumentos de \opcionesGrid
  se añade en Pregunta.to_latex(), NO se guarda en Opcion.contenido.
  Esto permite que la misma Opcion sea portable entre modos.
- 5 tests verdes (2 de Opcion + 3 de Pregunta).