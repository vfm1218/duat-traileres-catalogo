# Catálogo DUAT TRÁILERES

Catálogo **público y firmado** de próximos estrenos en Colombia y de sus avances oficiales en español
latinoamericano, común para todas las plataformas de DUAT VISION (móvil, PC y Android TV).

- **Alojamiento:** GitHub Pages (`catalogo.json` + `catalogo.json.sig`, firma ECDSA P-256 / SHA-256).
- **Automatización:** GitHub Actions cada seis horas (`vigilante/vigilante.py`, sin dependencias salvo `cryptography`).
- **Fuentes:** cartelera pública de Cine Colombia (fechas en Colombia, sinopsis, póster), canales oficiales de
  estudios y editoras en YouTube (`fuentes/canales.json`), YouTube Data API (solo lectura, `videos.list`) y Wikidata.
- **Reglas:** solo canales oficiales; solo vídeos públicos e insertables, no bloqueados en Colombia y con audio
  en español latino confirmado. Los casos dudosos quedan en `pendientes.json` y se aprueban en `fuentes/ajustes.json`.
  Sin duplicados. Los estrenos se retiran el día de su fecha. Nunca se descargan vídeos.

Este repositorio **no contiene** código de la aplicación, listas IPTV ni credenciales. Las claves viven solo en
los secretos del repositorio (`YT_API_KEY`, `CATALOG_SIGNING_KEY`).
