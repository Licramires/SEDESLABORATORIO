# Entrega SQA SI_Lab

Corte del paquete SQA: 11/12/2026. Resultados de campaña al 04/12/2026; alcance local, sin ejecución en producción.

## Archivos vigentes

- `TEST_PLAN_SI_LAB_OFICIAL_2026-12-11.docx` y `.pdf`: Test Plan oficial, versión 2.0. Actualiza el índice, el enfoque, las técnicas caja negra/blanca, los riesgos SQA, las seis fases STLC, las fechas, los entregables y el registro vigente de 183 casos.
- `TEST_PLAN_SI_LAB_ACTUALIZADO_2026-12-04.pdf`: copia anterior del plan, conservada como antecedente.
- `TEST_CASES_PROYECTO_EJECUTADOS 1 1.xlsx`: registro editable; conserva el resultado inicial y agrega la última ejecución, fuente y hoja `Reejecución 04-12-2026`.
- `REGISTRO_CASOS_SQA_SI_LAB.pdf`: vista PDF de los 183 casos.
- `REPORTE_DE_BUGS_PROYECTO 1.xlsx`: registro original conservado; agrega `Estado actual` con el cierre de los tres bugs.
- `REPORTE_BUGS_SI_LAB.pdf`: reporte separado para compartir.
- `Metricas_Calidad_SI_Lab.xlsx` y `METRICAS_CALIDAD_SI_LAB.pdf`: métricas y gráficos por estado, módulo y calidad.
- `RESULTADO_CALIDAD_CODIGO_SI_LAB.pdf`: conclusión, capturas de código y SonarQube, análisis del 11/12/2026 en main, calificación global SQA 80% y detalle de cuatro issues. Evidencias originales en `evidencias_calidad_sonar/`.
- `DEFENSA_FINAL_SI_LAB_ENTREGA_2026-12-11.pptx` y `.pdf`: defensa actualizada con supuestos, riesgos ocurridos resaltados, gráficos de métricas, capturas/enlaces de revisión, SonarQube y calificación SQA de 80%.
- `DEFENSA_FINAL_SI_LAB_VERIFICADA_ANTERIOR.pptx` y `.pdf`: versión previa conservada como antecedente.

## Lectura de estados

El registro actual contiene 182 casos exitosos, 0 pendientes y 1 fallo histórico por recertificar (`E2E-EXT-04`). Los ocho casos que estaban pendientes fueron ejecutados manualmente por el usuario y reportados como exitosos el 04/12/2026. El libro registra esta fuente sin atribuirse capturas que no se adjuntaron. `PUB-EXT-09` también pasó una reejecución dirigida el 26/10/2026. Los bugs `BUG-01`, `BUG-02` y `BUG-03` constan corregidos y verificados.

La reejecución de `E2E-EXT-04` verificó los flujos vinculados a `BUG-01` y `BUG-02`, pero no toda su matriz de botones, roles y estados. Por eso se conserva el fallo histórico hasta recertificar el caso completo. Este registro de prueba no representa un cuarto bug: los defectos observados durante ese caso son `BUG-01` y `BUG-02`, ambos cerrados y verificados; el caso amplio sigue fallido hasta su recertificación integral.

La compilación Release más reciente se ejecutó el 04/12/2026 y dio 0 errores y 0 advertencias. Las 389 pruebas de servidor y 28 pruebas JavaScript aprobadas corresponden a la ejecución documentada del 26/10/2026; no se repitieron en este corte.

No se envió ningún correo. Tras la defensa, enviar por separado el informe de calidad de código y el reporte de bugs al docente, con copia a Ing. Nibeth Mena, desde una sola persona de SQA. Producción, dispositivos físicos, geolocalización real y formularios institucionales definitivos quedan fuera de esta entrega.
