-- Filtre pandoc de nov-ia : chaque image est remplacée par son texte alternatif. Le Markdown
-- est destiné à une IA : une image n'y apporte que du bruit, et une image distante (pixel de
-- suivi d'un courriel ou d'une page HTML) serait chargée à l'aperçu du fichier.
function Image(image)
  return image.caption
end
