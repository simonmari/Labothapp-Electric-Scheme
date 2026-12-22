# -*- coding: utf-8 -*-
"""Traductions de l'interface : texte français -> (anglais, espagnol).

Les {0}, {1}, {t}… sont remplacés par des valeurs : ils doivent figurer dans chaque traduction.
Un texte absent de cette table s'affiche en français.
"""

T = {
    # ------------------------------------------------------------ menus et barre d'outils
    "&Fichier": ("&File", "&Archivo"),
    "&Édition": ("&Edit", "&Edición"),
    "F&olio": ("&Sheet", "&Hoja"),
    "&Outils": ("&Tools", "Herramien&tas"),
    "&Simulation": ("Si&mulation", "&Simulación"),
    "&Aide": ("&Help", "A&yuda"),
    "&Langue": ("&Language", "&Idioma"),
    "Nouveau projet": ("New project", "Nuevo proyecto"),
    "Ouvrir… (.elec ou QElectroTech .qet)": ("Open… (.elec or QElectroTech .qet)", "Abrir… (.elec o QElectroTech .qet)"),
    "Importer un projet QElectroTech (.qet)…": ("Import a QElectroTech project (.qet)…", "Importar un proyecto QElectroTech (.qet)…"),
    "Exemples": ("Examples", "Ejemplos"),
    "Enregistrer": ("Save", "Guardar"),
    "Enregistrer sous…": ("Save as…", "Guardar como…"),
    "Exporter en PDF (tous les folios)…": ("Export to PDF (all sheets)…", "Exportar a PDF (todas las hojas)…"),
    "Exporter le folio en image PNG…": ("Export sheet as PNG image…", "Exportar la hoja como imagen PNG…"),
    "Imprimer…": ("Print…", "Imprimir…"),
    "Quitter": ("Quit", "Salir"),
    "Annuler": ("Undo", "Deshacer"),
    "Rétablir": ("Redo", "Rehacer"),
    "Couper": ("Cut", "Cortar"),
    "Copier": ("Copy", "Copiar"),
    "Coller": ("Paste", "Pegar"),
    "Dupliquer": ("Duplicate", "Duplicar"),
    "Supprimer": ("Delete", "Eliminar"),
    "Tout sélectionner": ("Select all", "Seleccionar todo"),
    "Pivoter (R)": ("Rotate (R)", "Girar (R)"),
    "Miroir (M)": ("Mirror (M)", "Espejo (M)"),
    "Ajouter un folio": ("Add a sheet", "Añadir una hoja"),
    "Supprimer ce folio": ("Delete this sheet", "Eliminar esta hoja"),
    "Déplacer vers la gauche": ("Move left", "Mover a la izquierda"),
    "Déplacer vers la droite": ("Move right", "Mover a la derecha"),
    "Folio précédent": ("Previous sheet", "Hoja anterior"),
    "Folio suivant": ("Next sheet", "Hoja siguiente"),
    "Vérifier le schéma": ("Check the diagram", "Verificar el esquema"),
    "Numéroter les fils automatiquement": ("Number wires automatically", "Numerar los cables automáticamente"),
    "Nomenclature et plan de bornes…": ("Parts list and terminal plan…", "Lista de materiales y plano de bornes…"),
    "Éditeur de symboles…": ("Symbol editor…", "Editor de símbolos…"),
    "Démarrer la simulation": ("Start simulation", "Iniciar la simulación"),
    "Montrer le sens réel des électrons (du − vers le +)": ("Show the real electron direction (from − to +)",
                                                           "Mostrar el sentido real de los electrones (de − a +)"),
    "Décoché : sens conventionnel du courant (du + vers le −, de la phase vers le neutre).": (
        "Unchecked: conventional current direction (from + to −, from phase to neutral).",
        "Sin marcar: sentido convencional de la corriente (de + a −, de la fase al neutro)."),
    "Raccourcis et mode d'emploi": ("Shortcuts and user guide", "Atajos y modo de empleo"),
    "Outils": ("Tools", "Herramientas"),
    "Sélection (S)": ("Select (S)", "Selección (S)"),
    "Sélectionner et déplacer": ("Select and move", "Seleccionar y mover"),
    "Fil (W)": ("Wire (W)", "Cable (W)"),
    "Tracer un fil : clique de borne en borne": ("Draw a wire: click from terminal to terminal",
                                                 "Trazar un cable: haz clic de borne en borne"),
    "Texte (T)": ("Text (T)", "Texto (T)"),
    "Ajouter un texte libre": ("Add free text", "Añadir un texto libre"),
    "Vérifier": ("Check", "Verificar"),
    "▶ Démarrer la simulation": ("▶ Start simulation", "▶ Iniciar la simulación"),
    "■ Arrêter la simulation": ("■ Stop simulation", "■ Detener la simulación"),
    "La langue sera appliquée après le redémarrage du programme. Redémarrer maintenant ?": (
        "The language will be applied after the program restarts. Restart now?",
        "El idioma se aplicará al reiniciar el programa. ¿Reiniciar ahora?"),

    # ------------------------------------------------------------ panneaux
    "Rechercher un symbole…": ("Search for a symbol…", "Buscar un símbolo…"),
    "Bibliothèque": ("Library", "Biblioteca"),
    "Propriétés": ("Properties", "Propiedades"),
    "Erreurs et alertes": ("Errors and warnings", "Errores y alertas"),
    "Erreurs et alertes ({0})": ("Errors and warnings ({0})", "Errores y alertas ({0})"),
    "🔧 Automatic Change": ("🔧 Automatic Change", "🔧 Cambio automático"),
    "Automatic Change": ("Automatic Change", "Cambio automático"),
    "Le programme propose une correction pour l'erreur sélectionnée et l'applique lui-même sur le plan (annulable avec Ctrl+Z).": (
        "The program suggests a fix for the selected error and applies it to the diagram itself (undo with Ctrl+Z).",
        "El programa propone una corrección para el error seleccionado y la aplica él mismo en el plano (se deshace con Ctrl+Z)."),
    "{0} — clique puis clique sur le folio, ou fais-le glisser": ("{0} — click, then click on the sheet, or drag it",
                                                                 "{0} — haz clic y luego clic en la hoja, o arrástralo"),
    "Simulation en cours": ("Simulation running", "Simulación en curso"),
    "Clique sur les boutons, interrupteurs,\ndisjoncteurs et prises du schéma.\nClic sur une bobine : forçage.\n\nPoints jaunes : alternatif (va-et-vient).\nPoints bleus : continu (du + vers le −).\n\nArrête la simulation (F5) pour modifier.": (
        "Click the buttons, switches,\nbreakers and sockets of the diagram.\nClick a coil: force it.\n\nYellow dots: AC (back and forth).\nBlue dots: DC (from + to −).\n\nStop the simulation (F5) to edit.",
        "Haz clic en los pulsadores, interruptores,\ninterruptores automáticos y tomas del esquema.\nClic en una bobina: forzado.\n\nPuntos amarillos: alterna (vaivén).\nPuntos azules: continua (de + a −).\n\nDetén la simulación (F5) para modificar."),
    "Folio": ("Sheet", "Hoja"),
    "Projet": ("Project", "Proyecto"),
    "Titre": ("Title", "Título"),
    "Indice": ("Revision", "Índice"),
    "Date": ("Date", "Fecha"),
    "Auteur": ("Author", "Autor"),
    "Société": ("Company", "Empresa"),
    "Auteur / société": ("Author / company", "Autor / empresa"),
    "Folio n°": ("Sheet no.", "Hoja n.º"),
    "{0} objets sélectionnés": ("{0} objects selected", "{0} objetos seleccionados"),
    "R : pivoter · M : miroir · Suppr : effacer\nCtrl+C / Ctrl+V : copier-coller": (
        "R: rotate · M: mirror · Del: delete\nCtrl+C / Ctrl+V: copy-paste",
        "R: girar · M: espejo · Supr: borrar\nCtrl+C / Ctrl+V: copiar-pegar"),
    "Fil": ("Wire", "Cable"),
    "Numéro": ("Number", "Número"),
    "Couleur": ("Colour", "Color"),
    "Section (mm²)": ("Cross-section (mm²)", "Sección (mm²)"),
    "Texte": ("Text", "Texto"),
    "Taille": ("Size", "Tamaño"),
    "Commandé par": ("Controlled by", "Controlado por"),
    "Repère": ("Tag", "Referencia"),
    "Fonction": ("Function", "Función"),
    "Sens": ("Direction", "Sentido"),
    "Nom (lie au renvoi de même nom)": ("Name (links to the link with the same name)",
                                        "Nombre (une con el reenvío del mismo nombre)"),
    "Fabricant": ("Manufacturer", "Fabricante"),
    "Référence": ("Part number", "Referencia de pieza"),
    "Position {0} · rotation {1}°": ("Position {0} · rotation {1}°", "Posición {0} · rotación {1}°"),
    " · miroir": (" · mirrored", " · espejo"),
    "SAUTÉ": ("BLOWN", "FUNDIDO"),
    "DÉCLENCHÉ": ("TRIPPED", "DISPARADO"),
    "FORCÉE": ("FORCED", "FORZADA"),
    "(aucune bobine)": ("(no coil)", "(sin bobina)"),
    "(sans folio précédent)": ("(no previous sheet)", "(sin hoja anterior)"),
    "(sans folio suivant)": ("(no next sheet)", "(sin hoja siguiente)"),
    "NO": ("NO", "NA"),
    "NF": ("NC", "NC"),
    "NO/NF": ("NO/NC", "NA/NC"),
    "Folio {0} « {1} » : {2}": ("Sheet {0} “{1}”: {2}", "Hoja {0} «{1}»: {2}"),
    "Folio {0}": ("Sheet {0}", "Hoja {0}"),
    "x {0}  y {1}   zone {2}": ("x {0}  y {1}   zone {2}", "x {0}  y {1}   zona {2}"),

    # ------------------------------------------------------------ fichiers
    "sans titre": ("untitled", "sin título"),
    "Enregistrer les modifications du projet ?": ("Save changes to the project?", "¿Guardar los cambios del proyecto?"),
    "Ouvrir un projet": ("Open a project", "Abrir un proyecto"),
    "Tous les schémas (*.elec *.qet);;Projets électriques (*.elec);;Projets QElectroTech (*.qet);;Tous les fichiers (*.*)": (
        "All diagrams (*.elec *.qet);;Electrical projects (*.elec);;QElectroTech projects (*.qet);;All files (*.*)",
        "Todos los esquemas (*.elec *.qet);;Proyectos eléctricos (*.elec);;Proyectos QElectroTech (*.qet);;Todos los archivos (*.*)"),
    "Impossible d'ouvrir ce fichier :\n{0}": ("Cannot open this file:\n{0}", "No se puede abrir este archivo:\n{0}"),
    "Projet ouvert : {0}": ("Project opened: {0}", "Proyecto abierto: {0}"),
    "Importer un projet QElectroTech": ("Import a QElectroTech project", "Importar un proyecto QElectroTech"),
    "Projets QElectroTech (*.qet)": ("QElectroTech projects (*.qet)", "Proyectos QElectroTech (*.qet)"),
    "Impossible d'importer ce fichier QElectroTech :\n{0}": ("Cannot import this QElectroTech file:\n{0}",
                                                             "No se puede importar este archivo QElectroTech:\n{0}"),
    "Import QElectroTech": ("QElectroTech import", "Importación QElectroTech"),
    "Fichier importé : {0}\n\n{1}\n\nLe fichier d'origine n'est pas modifié. Utilise « Enregistrer » pour garder une copie .elec.": (
        "File imported: {0}\n\n{1}\n\nThe original file is not modified. Use “Save” to keep an .elec copy.",
        "Archivo importado: {0}\n\n{1}\n\nEl archivo original no se modifica. Usa «Guardar» para conservar una copia .elec."),
    "Importé depuis QElectroTech : {0}": ("Imported from QElectroTech: {0}", "Importado desde QElectroTech: {0}"),
    "Moteur, éclairage et prises (démarrage direct)": ("Motor, lighting and sockets (direct-on-line start)",
                                                       "Motor, iluminación y tomas (arranque directo)"),
    "Alimentation 24 V continu (convertisseur AC/DC) et relais": ("24 V DC power supply (AC/DC converter) and relay",
                                                                  "Fuente de 24 V continua (convertidor AC/DC) y relé"),
    "Inverseur de sens de marche (2 contacteurs verrouillés)": ("Forward/reverse starter (2 interlocked contactors)",
                                                                "Inversor de giro (2 contactores enclavados)"),
    "Télérupteur et minuterie d'escalier": ("Impulse relay and staircase timer", "Telerruptor y minutero de escalera"),
    "Transformateur 230/24 V AC : pompe à flotteur": ("230/24 V AC transformer: float-switch pump",
                                                      "Transformador 230/24 V AC: bomba con flotador"),
    "Tableau électrique d'un logement (NF C 15-100)": ("Home distribution board (NF C 15-100)",
                                                       "Cuadro eléctrico de una vivienda (NF C 15-100)"),
    "(aucun exemple trouvé)": ("(no example found)", "(no se encontró ningún ejemplo)"),
    "Le fichier d'exemple est introuvable.": ("The example file cannot be found.", "No se encuentra el archivo de ejemplo."),
    "Exemple ouvert (une copie : l'original n'est jamais modifié). Lis la note sur le folio, puis appuie sur F5 pour lancer la simulation.": (
        "Example opened (a copy: the original is never modified). Read the note on the sheet, then press F5 to start the simulation.",
        "Ejemplo abierto (una copia: el original nunca se modifica). Lee la nota de la hoja y pulsa F5 para iniciar la simulación."),
    "Enregistrement impossible :\n{0}": ("Cannot save:\n{0}", "No se puede guardar:\n{0}"),
    "Enregistré : {0}": ("Saved: {0}", "Guardado: {0}"),
    "Enregistrer le projet": ("Save the project", "Guardar el proyecto"),
    "Projets électriques (*.elec)": ("Electrical projects (*.elec)", "Proyectos eléctricos (*.elec)"),
    "Exporter en PDF": ("Export to PDF", "Exportar a PDF"),
    "PDF (*.pdf)": ("PDF (*.pdf)", "PDF (*.pdf)"),
    "PDF créé : {0}": ("PDF created: {0}", "PDF creado: {0}"),
    "Exporter le folio en PNG": ("Export the sheet as PNG", "Exportar la hoja en PNG"),
    "Image PNG (*.png)": ("PNG image (*.png)", "Imagen PNG (*.png)"),
    "Image créée : {0}": ("Image created: {0}", "Imagen creada: {0}"),
    "Erreur inattendue": ("Unexpected error", "Error inesperado"),
    "{0}\n\nDétails enregistrés dans erreurs.log": ("{0}\n\nDetails saved in erreurs.log", "{0}\n\nDetalles guardados en erreurs.log"),
    "Nouveau folio": ("New sheet", "Nueva hoja"),
    "Schéma de puissance": ("Power circuit", "Esquema de potencia"),
    "Ce fichier n'est pas un projet Labothapp Electric Scheme.": ("This file is not a Labothapp Electric Scheme project.",
                                                                 "Este archivo no es un proyecto de Labothapp Electric Scheme."),

    # ------------------------------------------------------------ édition
    "Sélection : clique ou encadre pour sélectionner, glisse pour déplacer. R pivote, M miroir, Suppr efface.": (
        "Select: click or drag a box to select, drag to move. R rotates, M mirrors, Del deletes.",
        "Selección: haz clic o encuadra para seleccionar, arrastra para mover. R gira, M espejo, Supr borra."),
    "Fil : clique sur une borne, puis à chaque coude, puis sur la borne d'arrivée. Double-clic ou clic droit pour terminer, Échap pour annuler.": (
        "Wire: click a terminal, then at each bend, then on the end terminal. Double-click or right-click to finish, Esc to cancel.",
        "Cable: haz clic en una borne, luego en cada codo y luego en la borne de llegada. Doble clic o clic derecho para terminar, Esc para cancelar."),
    "Placement : clique sur le folio pour poser le symbole (R pour pivoter). Échap pour arrêter.": (
        "Placing: click on the sheet to place the symbol (R to rotate). Esc to stop.",
        "Colocación: haz clic en la hoja para colocar el símbolo (R para girar). Esc para terminar."),
    "Texte : clique à l'endroit du texte.": ("Text: click where the text should go.", "Texto: haz clic donde irá el texto."),
    "{0} placé{1}. Clique à nouveau pour en poser un autre, Échap pour arrêter.": (
        "{0} placed{1}. Click again to place another one, Esc to stop.",
        "{0} colocado{1}. Haz clic de nuevo para colocar otro, Esc para terminar."),
    "Texte à afficher :": ("Text to display:", "Texto a mostrar:"),
    "Impossible : après rotation / retournement, l'appareil chevaucherait un autre appareil. Écarte-le d'abord.": (
        "Not possible: after rotating / flipping, the device would overlap another device. Move it away first.",
        "Imposible: tras girarlo o voltearlo, el aparato se superpondría a otro aparato. Apártalo primero."),
    "Déplacement limité : les appareils ne peuvent pas se chevaucher (seuls les fils peuvent se croiser).": (
        "Movement limited: devices cannot overlap (only wires may cross).",
        "Desplazamiento limitado: los aparatos no pueden superponerse (solo los cables pueden cruzarse)."),
    "{0} élément(s) de schéma": ("{0} diagram element(s)", "{0} elemento(s) de esquema"),
    "Copié : {0} élément(s), {1} fil(s).": ("Copied: {0} element(s), {1} wire(s).", "Copiado: {0} elemento(s), {1} cable(s)."),
    "Un projet doit garder au moins un folio.": ("A project must keep at least one sheet.", "Un proyecto debe conservar al menos una hoja."),
    "Supprimer le folio « {0} » et tout son contenu ?": ("Delete sheet “{0}” and all its content?",
                                                          "¿Eliminar la hoja «{0}» y todo su contenido?"),
    "Fils numérotés : {0} potentiels numérotés (L1, L2, L3, N, PE pour le réseau).": (
        "Wires numbered: {0} potentials numbered (L1, L2, L3, N, PE for the mains).",
        "Cables numerados: {0} potenciales numerados (L1, L2, L3, N, PE para la red)."),

    # ------------------------------------------------------------ vérification
    "Vérification": ("Check", "Verificación"),
    "Vérification : {0} erreur(s), {1} alerte(s).": ("Check: {0} error(s), {1} warning(s).",
                                                     "Verificación: {0} error(es), {1} alerta(s)."),
    "Vérification : aucun problème trouvé.": ("Check: no problems found.", "Verificación: no se encontró ningún problema."),
    "✔  {0} : aucun problème.": ("✔  {0}: no problems.", "✔  {0}: ningún problema."),
    "\n🔧 Correction possible : {0}": ("\n🔧 Possible fix: {0}", "\n🔧 Corrección posible: {0}"),
    "{0} problème(s) corrigeable(s) automatiquement (marqués 🔧) : sélectionne-en un puis clique sur le bouton.": (
        "{0} problem(s) can be fixed automatically (marked 🔧): select one, then click the button.",
        "{0} problema(s) corregible(s) automáticamente (marcados 🔧): selecciona uno y haz clic en el botón."),
    "Arrête la simulation (F5) avant de modifier le plan.": ("Stop the simulation (F5) before changing the diagram.",
                                                             "Detén la simulación (F5) antes de modificar el plano."),
    "Problème :\n{0}\n\nLe programme propose :\n{1}\n\nAppliquer cette modification au plan ? (Ctrl+Z pour annuler ensuite)": (
        "Problem:\n{0}\n\nThe program suggests:\n{1}\n\nApply this change to the diagram? (Ctrl+Z to undo afterwards)",
        "Problema:\n{0}\n\nEl programa propone:\n{1}\n\n¿Aplicar esta modificación al plano? (Ctrl+Z para deshacer después)"),
    "Automatic Change appliqué : {0}  Il reste {1} problème(s).": ("Automatic Change applied: {0}  {1} problem(s) left.",
                                                                    "Cambio automático aplicado: {0}  Quedan {1} problema(s)."),
    "Mode d'emploi": ("User guide", "Modo de empleo"),

    # ------------------------------------------------------------ simulation (fenêtre)
    "Simulation": ("Simulation", "Simulación"),
    "Simulation impossible :\n{0}": ("Simulation not possible:\n{0}", "Simulación imposible:\n{0}"),
    "SIMULATION : clique sur les boutons, interrupteurs, disjoncteurs, prises et bobines (forçage). F5 pour arrêter.": (
        "SIMULATION: click the buttons, switches, breakers, sockets and coils (forcing). F5 to stop.",
        "SIMULACIÓN: haz clic en pulsadores, interruptores, interruptores automáticos, tomas y bobinas (forzado). F5 para detener."),
    "Simulation arrêtée.": ("Simulation stopped.", "Simulación detenida."),
    "Points animés : sens réel des électrons (du − vers le +).": ("Animated dots: real electron direction (from − to +).",
                                                                  "Puntos animados: sentido real de los electrones (de − a +)."),
    "Points animés : sens conventionnel du courant (du + vers le −).": ("Animated dots: conventional current direction (from + to −).",
                                                                        "Puntos animados: sentido convencional de la corriente (de + a −)."),
    "Erreur de simulation :\n{0}": ("Simulation error:\n{0}", "Error de simulación:\n{0}"),

    # ------------------------------------------------------------ nomenclature
    "Nomenclature et plan de bornes": ("Parts list and terminal plan", "Lista de materiales y plano de bornes"),
    "Liste du matériel (détaillée)": ("Parts list (detailed)", "Lista de materiales (detallada)"),
    "Liste du matériel (groupée)": ("Parts list (grouped)", "Lista de materiales (agrupada)"),
    "Plan de bornes": ("Terminal plan", "Plano de bornes"),
    "Aucune ligne : ajoute des éléments (ou des bornes -X pour le plan de bornes).": (
        "No rows: add elements (or -X terminals for the terminal plan).",
        "Ninguna fila: añade elementos (o bornes -X para el plano de bornes)."),
    "Exporter en CSV (Excel)…": ("Export to CSV (Excel)…", "Exportar a CSV (Excel)…"),
    "Exporter en CSV": ("Export to CSV", "Exportar a CSV"),
    "CSV (*.csv)": ("CSV (*.csv)", "CSV (*.csv)"),
    "Export": ("Export", "Exportación"),
    "Fichier créé :\n{0}": ("File created:\n{0}", "Archivo creado:\n{0}"),
    "Désignation": ("Description", "Designación"),
    "Caractéristiques": ("Characteristics", "Características"),
    "Position": ("Position", "Posición"),
    "Quantité": ("Quantity", "Cantidad"),
    "Repères": ("Tags", "Referencias"),
    "Bornier": ("Terminal strip", "Regleta"),
    "Borne": ("Terminal", "Borne"),
    "Côté haut (relié à)": ("Top side (connected to)", "Lado superior (conectado a)"),
    "Côté bas (relié à)": ("Bottom side (connected to)", "Lado inferior (conectado a)"),
    "Fil n°": ("Wire no.", "Cable n.º"),
    "{0} A courbe {1}": ("{0} A curve {1}", "{0} A curva {1}"),
    "{0} A, {1} mA": ("{0} A, {1} mA", "{0} A, {1} mA"),
    ", {0} mA": (", {0} mA", ", {0} mA"),
    "réglage {0} A": ("setting {0} A", "ajuste {0} A"),
    "{0} V / {1} V, {2} VA": ("{0} V / {1} V, {2} VA", "{0} V / {1} V, {2} VA"),
    "bobine {0} V": ("coil {0} V", "bobina {0} V"),

    # ------------------------------------------------------------ erreurs du schéma (checks)
    "folio suivant": ("next-sheet", "de hoja siguiente"),
    "folio précédent": ("previous-sheet", "de hoja anterior"),
    "Les deux renvois « {0} » ({1}, {2}) sont des renvois {3} : il faut un renvoi folio suivant et un renvoi folio précédent.": (
        "Both links “{0}” ({1}, {2}) are {3} links: you need one next-sheet link and one previous-sheet link.",
        "Los dos reenvíos «{0}» ({1}, {2}) son reenvíos {3}: hace falta un reenvío a hoja siguiente y uno de hoja anterior."),
    "Changer celui du {0} en renvoi {1}": ("Change the one on {0} into a {1} link", "Cambiar el de la {0} por un reenvío {1}"),
    "{0} renvois {1} s'appellent « {2} » : un renvoi folio suivant ne se lie qu'à un seul renvoi folio précédent. Renomme-les.": (
        "{0} {1} links are named “{2}”: a next-sheet link pairs with only one previous-sheet link. Rename them.",
        "{0} reenvíos {1} se llaman «{2}»: un reenvío a hoja siguiente solo se une a un reenvío de hoja anterior. Cámbiales el nombre."),
    "Renvoi folio suivant « {0} » (folio {1}) : aucun renvoi folio précédent « {2} » ne reprend le circuit.": (
        "Next-sheet link “{0}” (sheet {1}): no previous-sheet link “{2}” picks up the circuit.",
        "Reenvío a hoja siguiente «{0}» (hoja {1}): ningún reenvío de hoja anterior «{2}» retoma el circuito."),
    "Renvoi folio précédent « {0} » (folio {1}) : aucun renvoi folio suivant « {2} » n'amène le circuit.": (
        "Previous-sheet link “{0}” (sheet {1}): no next-sheet link “{2}” brings the circuit in.",
        "Reenvío de hoja anterior «{0}» (hoja {1}): ningún reenvío a hoja siguiente «{2}» trae el circuito."),
    "Renvoi « {0} » : le renvoi folio suivant est au folio {1} et le renvoi folio précédent au folio {2}, avant lui.": (
        "Link “{0}”: the next-sheet link is on sheet {1} and the previous-sheet link on sheet {2}, before it.",
        "Reenvío «{0}»: el reenvío a hoja siguiente está en la hoja {1} y el de hoja anterior en la hoja {2}, antes que él."),
    "Inverser les deux renvois": ("Swap the two links", "Invertir los dos reenvíos"),
    "Relier la borne PE de {t} au conducteur de terre le plus proche du folio (fil vert/jaune tracé automatiquement, sans traverser d'appareil). S'il n'y a pas de terre sur ce folio : ajouter une prise de terre juste à côté et la relier.": (
        "Connect the PE terminal of {t} to the nearest earth conductor on the sheet (green/yellow wire drawn automatically, without crossing any device). If there is no earth on this sheet: add an earth electrode right next to it and connect it.",
        "Conectar la borne PE de {t} al conductor de tierra más cercano de la hoja (cable verde/amarillo trazado automáticamente, sin atravesar ningún aparato). Si no hay tierra en esta hoja: añadir una toma de tierra justo al lado y conectarla."),
    "fil de terre tracé": ("earth wire drawn", "cable de tierra trazado"),
    "prise de terre ajoutée": ("earth electrode added", "toma de tierra añadida"),
    "Aucune alimentation (réseau) dans le projet : rien ne pourra être simulé.": (
        "No power supply (mains) in the project: nothing can be simulated.",
        "No hay alimentación (red) en el proyecto: no se podrá simular nada."),
    "Ajouter un réseau monophasé 230 V sur le premier folio, à droite du schéma (il restera à le câbler).": (
        "Add a 230 V single-phase supply on the first sheet, to the right of the diagram (it will still need wiring).",
        "Añadir una red monofásica de 230 V en la primera hoja, a la derecha del esquema (quedará por cablearla)."),
    "{0} et {1} se chevauchent (folio {2}) : les appareils ne doivent pas se superposer.": (
        "{0} and {1} overlap (sheet {2}): devices must not overlap.",
        "{0} y {1} se superponen (hoja {2}): los aparatos no deben superponerse."),
    "Écarter les appareils qui se chevauchent sur le folio {0} (le plus petit est déplacé vers la place libre la plus proche, ses fils suivent).": (
        "Separate the overlapping devices on sheet {0} (the smallest moves to the nearest free spot, its wires follow).",
        "Separar los aparatos superpuestos en la hoja {0} (el más pequeño se mueve al lugar libre más cercano y sus cables lo siguen)."),
    "Symbole inconnu « {0} » (symbole personnel supprimé ?)": ("Unknown symbol “{0}” (custom symbol deleted?)",
                                                              "Símbolo desconocido «{0}» (¿símbolo personal eliminado?)"),
    "Supprimer cet élément dont le symbole n'existe plus.": ("Delete this element whose symbol no longer exists.",
                                                             "Eliminar este elemento cuyo símbolo ya no existe."),
    "{0} n'est relié à rien.": ("{0} is not connected to anything.", "{0} no está conectado a nada."),
    "{0} : borne de terre PE non raccordée (masse non protégée).": ("{0}: PE earth terminal not connected (unprotected exposed part).",
                                                                    "{0}: borne de tierra PE sin conectar (masa no protegida)."),
    "{0} : borne(s) non raccordée(s) : {1}.": ("{0}: unconnected terminal(s): {1}.", "{0}: borne(s) sin conectar: {1}."),
    "Fil en l'air (folio {0}) : une extrémité n'est reliée à rien.": ("Dangling wire (sheet {0}): one end is not connected to anything.",
                                                                       "Cable suelto (hoja {0}): un extremo no está conectado a nada."),
    "Supprimer ce fil en l'air.": ("Delete this dangling wire.", "Eliminar este cable suelto."),
    "Repère -{0} utilisé {1} fois.": ("Tag -{0} used {1} times.", "Referencia -{0} usada {1} veces."),
    "Garder -{0} sur le premier et renuméroter les {1} autre(s) avec les repères {2} libres suivants. Les contacts restent sur -{3}.": (
        "Keep -{0} on the first one and renumber the {1} other(s) with the next free {2} tags. The contacts stay on -{3}.",
        "Mantener -{0} en el primero y renumerar los otros {1} con las siguientes referencias {2} libres. Los contactos se quedan en -{3}."),
    "Relier ce contact à -{0}, la seule bobine qui ne commande encore aucun contact (repère du contact → {1}).": (
        "Link this contact to -{0}, the only coil that does not control any contact yet (contact tag → {1}).",
        "Asociar este contacto a -{0}, la única bobina que todavía no controla ningún contacto (referencia del contacto → {1})."),
    "Contact -{0} : aucune bobine ni relais thermique -{1} ne le commande.": (
        "Contact -{0}: no coil or overload relay -{1} controls it.",
        "Contacto -{0}: ninguna bobina ni relé térmico -{1} lo controla."),
    "-{0} ne commande aucun contact.": ("-{0} does not control any contact.", "-{0} no controla ningún contacto."),
    "{0} n'est protégé par aucun disjoncteur ni fusible.": ("{0} is not protected by any circuit breaker or fuse.",
                                                            "{0} no está protegido por ningún interruptor automático ni fusible."),
    "Transformer {0} (juste en amont) en disjoncteur différentiel 30 mA.": (
        "Turn {0} (just upstream) into a 30 mA RCBO.",
        "Convertir {0} (justo aguas arriba) en un interruptor automático diferencial de 30 mA."),
    "Prise {0} sans différentiel 30 mA en amont (obligatoire, NF C 15-100).": (
        "Socket {0} without a 30 mA RCD upstream (mandatory, NF C 15-100).",
        "Toma {0} sin diferencial de 30 mA aguas arriba (obligatorio, NF C 15-100)."),
    "Passer ce fil de {0} à {1} mm² (admet {2} A, calibre {3:g} A).": (
        "Change this wire from {0} to {1} mm² (carries {2} A, rating {3:g} A).",
        "Pasar este cable de {0} a {1} mm² (admite {2} A, calibre {3:g} A)."),
    "Fil de {0} mm² protégé par {1} de {2:g} A (maximum {3} A).": (
        "{0} mm² wire protected by {1} rated {2:g} A (maximum {3} A).",
        "Cable de {0} mm² protegido por {1} de {2:g} A (máximo {3} A)."),

    # ------------------------------------------------------------ erreurs de simulation
    "phase–neutre": ("phase–neutral", "fase–neutro"),
    "phase–terre": ("phase–earth", "fase–tierra"),
    "entre phases (": ("between phases (", "entre fases ("),
    "{0} retombe dès qu'on relâche {1} : aucun contact d'auto-maintien de {2} n'est câblé en parallèle du bouton (normal seulement pour une commande « tant qu'on appuie »).": (
        "{0} drops out as soon as {1} is released: no self-holding contact of {2} is wired in parallel with the button (normal only for a “hold to run” control).",
        "{0} cae en cuanto se suelta {1}: ningún contacto de autorretención de {2} está cableado en paralelo con el pulsador (normal solo para un mando «mientras se pulsa»)."),
    "Circuit instable : {0} s'active et se coupe en boucle (la bobine coupe sa propre alimentation ?).": (
        "Unstable circuit: {0} switches on and off in a loop (does the coil cut its own supply?).",
        "Circuito inestable: {0} se activa y se desactiva en bucle (¿la bobina corta su propia alimentación?)."),
    "Court-circuit {0} : {1} ({2:g} A) a déclenché. Courant de défaut : {3:.0f} A.": (
        "Short circuit {0}: {1} ({2:g} A) tripped. Fault current: {3:.0f} A.",
        "Cortocircuito {0}: {1} ({2:g} A) ha disparado. Corriente de falla: {3:.0f} A."),
    "Court-circuit {0} NON PROTÉGÉ ({1:.0f} A) : aucun disjoncteur ni fusible n'a coupé, le réseau a disjoncté. Ajoute une protection en tête du circuit. Clique sur le réseau pour le réarmer.": (
        "UNPROTECTED short circuit {0} ({1:.0f} A): no breaker or fuse cut it off, the mains supply tripped. Add a protection at the head of the circuit. Click the mains supply to reset it.",
        "Cortocircuito {0} SIN PROTECCIÓN ({1:.0f} A): ningún interruptor automático ni fusible ha cortado, la red ha disparado. Añade una protección en la cabecera del circuito. Haz clic en la red para rearmarla."),
    "Fuite à la terre : {0} ({1:g} mA) a déclenché (fuite {2:.0f} mA). Causes possibles : phase ou neutre relié au PE, neutres de deux circuits mélangés, défaut d'isolement.": (
        "Earth leakage: {0} ({1:g} mA) tripped (leakage {2:.0f} mA). Possible causes: phase or neutral connected to PE, neutrals of two circuits mixed, insulation fault.",
        "Fuga a tierra: {0} ({1:g} mA) ha disparado (fuga {2:.0f} mA). Causas posibles: fase o neutro conectado al PE, neutros de dos circuitos mezclados, defecto de aislamiento."),
    "Surcharge moteur : relais thermique {0} déclenché ({1:.1f} A pour {2:g} A). Son contact 95-96 doit couper la commande. Clique dessus pour le réarmer.": (
        "Motor overload: overload relay {0} tripped ({1:.1f} A for {2:g} A). Its 95-96 contact must cut the control circuit. Click it to reset it.",
        "Sobrecarga del motor: relé térmico {0} disparado ({1:.1f} A para {2:g} A). Su contacto 95-96 debe cortar el mando. Haz clic en él para rearmarlo."),
    "Surcharge : {0} ({1:g} A) traversé par {2:.1f} A → déclenchement thermique.": (
        "Overload: {0} ({1:g} A) carrying {2:.1f} A → thermal trip.",
        "Sobrecarga: {0} ({1:g} A) recorrido por {2:.1f} A → disparo térmico."),
    "{0} détruit : alimenté en {1:.0f} V au lieu de {2:g} V. Clique dessus pour le remplacer.": (
        "{0} destroyed: supplied with {1:.0f} V instead of {2:g} V. Click it to replace it.",
        "{0} destruido: alimentado con {1:.0f} V en lugar de {2:g} V. Haz clic en él para sustituirlo."),
    "{0} détruit : {1:.0f} V entre phases au lieu de {2:g} V.": (
        "{0} destroyed: {1:.0f} V between phases instead of {2:g} V.",
        "{0} destruido: {1:.0f} V entre fases en lugar de {2:g} V."),
    "Courant dans le conducteur de protection PE : le PE sert de neutre ou une masse est en défaut.": (
        "Current in the PE protective conductor: PE is being used as neutral or an exposed part is faulty.",
        "Corriente en el conductor de protección PE: el PE se usa como neutro o una masa tiene un defecto."),
    "la bobine ne colle pas": ("the coil does not pull in", "la bobina no se activa"),
    "fonctionnement anormal": ("abnormal operation", "funcionamiento anormal"),
    "{0} : tension insuffisante ({1:.0f} V au lieu de {2:g} V), {3}. Récepteurs branchés en série ?": (
        "{0}: voltage too low ({1:.0f} V instead of {2:g} V), {3}. Loads wired in series?",
        "{0}: tensión insuficiente ({1:.0f} V en lugar de {2:g} V), {3}. ¿Receptores conectados en serie?"),
    "{0} est éteint mais reste à {1:.0f} V par rapport à la terre : l'interrupteur coupe sans doute le neutre au lieu de la phase (danger au changement d'ampoule).": (
        "{0} is off but stays at {1:.0f} V to earth: the switch probably cuts the neutral instead of the phase (danger when changing the bulb).",
        "{0} está apagado pero sigue a {1:.0f} V respecto a tierra: el interruptor probablemente corta el neutro en lugar de la fase (peligro al cambiar la bombilla)."),
    "{0} : une phase manque (marche en monophasé), le moteur force et chauffe.": (
        "{0}: a phase is missing (single-phasing), the motor strains and overheats.",
        "{0}: falta una fase (funciona en monofásico), el motor fuerza y se calienta."),
    "{0} : tension insuffisante ({1:.0f} V).": ("{0}: voltage too low ({1:.0f} V).", "{0}: tensión insuficiente ({1:.0f} V)."),
    "{0} en surcharge ou court-circuit au secondaire ({1:.1f} A pour {2:.1f} A).": (
        "{0} overloaded or short-circuited on the secondary ({1:.1f} A for {2:.1f} A).",
        "{0} en sobrecarga o cortocircuito en el secundario ({1:.1f} A para {2:.1f} A)."),

    # ------------------------------------------------------------ éditeur de symboles
    "Éditeur de symboles personnels": ("Custom symbol editor", "Editor de símbolos personales"),
    "Mes symboles": ("My symbols", "Mis símbolos"),
    "Nouveau symbole": ("New symbol", "Nuevo símbolo"),
    "Supprimer ce symbole": ("Delete this symbol", "Eliminar este símbolo"),
    "Sélection": ("Select", "Selección"),
    "Trait": ("Line", "Línea"),
    "Rectangle": ("Rectangle", "Rectángulo"),
    "Cercle": ("Circle", "Círculo"),
    "Effacer le dernier trait": ("Erase the last line", "Borrar la última línea"),
    "Grille : 5 unités. Les bornes se placent sur la grille de 10 (là où les fils s'accrochent).\nSélection + Suppr pour effacer un élément.": (
        "Grid: 5 units. Terminals snap to the 10 grid (where wires attach).\nSelect + Del to erase an item.",
        "Cuadrícula: 5 unidades. Los bornes se colocan en la cuadrícula de 10 (donde se enganchan los cables).\nSelección + Supr para borrar un elemento."),
    "Nom": ("Name", "Nombre"),
    "Préfixe du repère": ("Tag prefix", "Prefijo de la referencia"),
    "Tension (V)": ("Voltage (V)", "Tensión (V)"),
    "Puissance (W)": ("Power (W)", "Potencia (W)"),
    "Enregistrer le symbole": ("Save the symbol", "Guardar el símbolo"),
    "Fermer": ("Close", "Cerrar"),
    "Symbole": ("Symbol", "Símbolo"),
    "Abandonner les modifications en cours ?": ("Discard the current changes?", "¿Descartar los cambios en curso?"),
    "Supprimer « {0} » ? Les schémas qui l'utilisent afficheront un symbole inconnu.": (
        "Delete “{0}”? Diagrams that use it will show an unknown symbol.",
        "¿Eliminar «{0}»? Los esquemas que lo usan mostrarán un símbolo desconocido."),
    "Donne un nom au symbole.": ("Give the symbol a name.", "Ponle un nombre al símbolo."),
    "Le symbole est vide : dessine-le d'abord.": ("The symbol is empty: draw it first.", "El símbolo está vacío: dibújalo primero."),
    "Ce comportement demande au moins 2 bornes.": ("This behaviour needs at least 2 terminals.", "Este comportamiento requiere al menos 2 bornes."),
    "« {0} » enregistré dans la catégorie « Mes symboles ».": ("“{0}” saved in the “My symbols” category.",
                                                              "«{0}» guardado en la categoría «Mis símbolos»."),
    "Texte du symbole :": ("Symbol text:", "Texto del símbolo:"),
    "Nom de la borne :": ("Terminal name:", "Nombre de la borne:"),
    "Aucun (dessin seulement)": ("None (drawing only)", "Ninguno (solo dibujo)"),
    "Récepteur (2 premières bornes)": ("Load (first 2 terminals)", "Receptor (2 primeros bornes)"),
    "Lampe (2 premières bornes)": ("Lamp (first 2 terminals)", "Lámpara (2 primeros bornes)"),
    "Contact NO esclave (2 premières bornes)": ("Slave NO contact (first 2 terminals)", "Contacto NA esclavo (2 primeros bornes)"),
    "Contact NF esclave (2 premières bornes)": ("Slave NC contact (first 2 terminals)", "Contacto NC esclavo (2 primeros bornes)"),
    "Bouton poussoir NO": ("NO push button", "Pulsador NA"),
    "Bouton poussoir NF": ("NC push button", "Pulsador NC"),
    "Interrupteur": ("Switch", "Interruptor"),

    # ------------------------------------------------------------ import QElectroTech
    "Projet importé": ("Imported project", "Proyecto importado"),
    "Importé (QElectroTech)": ("Imported (QElectroTech)", "Importado (QElectroTech)"),
    "Ce fichier n'est pas un projet QElectroTech.": ("This file is not a QElectroTech project.", "Este archivo no es un proyecto QElectroTech."),
    "Ce projet QElectroTech ne contient aucun folio.": ("This QElectroTech project contains no sheet.", "Este proyecto QElectroTech no contiene ninguna hoja."),
    "{0} folio(s), {1} élément(s), {2} fil(s) importés.": ("{0} sheet(s), {1} element(s), {2} wire(s) imported.",
                                                           "{0} hoja(s), {1} elemento(s), {2} cable(s) importados."),
    "{0} élément(s) reconnus et simulables.": ("{0} element(s) recognised and simulable.", "{0} elemento(s) reconocidos y simulables."),
    "Tension déduite du circuit pour {0} bobine(s)/récepteur(s) (modifiable dans les propriétés).": (
        "Voltage deduced from the circuit for {0} coil(s)/load(s) (can be changed in the properties).",
        "Tensión deducida del circuito para {0} bobina(s)/receptor(es) (modificable en las propiedades)."),
    "{0} dessin(s) sans borne (cadres, rails, étiquettes) repris tels quels.": (
        "{0} drawing(s) without terminals (frames, rails, labels) kept as they are.",
        "{0} dibujo(s) sin bornes (marcos, carriles, etiquetas) conservados tal cual."),
    "{0} fil(s) ignorés : ils touchent un élément absent du fichier.": (
        "{0} wire(s) ignored: they touch an element missing from the file.",
        "{0} cable(s) ignorados: tocan un elemento ausente del archivo."),
    "{0} élément(s) gardés en dessin seulement (non reconnus) : ": (
        "{0} element(s) kept as drawings only (not recognised): ",
        "{0} elemento(s) conservados solo como dibujo (no reconocidos): "),

    # ------------------------------------------------------------ bibliothèque : catégories
    "Alimentation": ("Power supply", "Alimentación"),
    "Protection": ("Protection", "Protección"),
    "Commande": ("Control", "Mando"),
    "Domestique": ("Domestic", "Doméstico"),
    "Relais et contacteurs": ("Relays and contactors", "Relés y contactores"),
    "Contacts (esclaves)": ("Contacts (slaves)", "Contactos (esclavos)"),
    "Récepteurs": ("Loads", "Receptores"),
    "Raccordement": ("Connection", "Conexión"),

    # ------------------------------------------------------------ bibliothèque : symboles
    "Réseau triphasé 400 V + N": ("Three-phase supply 400 V + N", "Red trifásica 400 V + N"),
    "Réseau 400 V 3~+N": ("Mains 400 V 3~+N", "Red 400 V 3~+N"),
    "Réseau monophasé 230 V": ("Single-phase supply 230 V", "Red monofásica 230 V"),
    "Réseau 230 V": ("Mains 230 V", "Red 230 V"),
    "Prise de terre": ("Earth electrode", "Toma de tierra"),
    "Transformateur": ("Transformer", "Transformador"),
    "Alimentation 24 V continu": ("24 V DC power supply", "Fuente de 24 V continua"),
    "Disjoncteur 1P": ("Circuit breaker 1P", "Interruptor automático 1P"),
    "Disjoncteur 1P+N": ("Circuit breaker 1P+N", "Interruptor automático 1P+N"),
    "Interrupteur différentiel 1P+N": ("RCD 1P+N", "Interruptor diferencial 1P+N"),
    "Disjoncteur différentiel 1P+N": ("RCBO 1P+N", "Interruptor automático diferencial 1P+N"),
    "Disjoncteur 3P": ("Circuit breaker 3P", "Interruptor automático 3P"),
    "Disjoncteur 3P+N": ("Circuit breaker 3P+N", "Interruptor automático 3P+N"),
    "Interrupteur différentiel 3P+N": ("RCD 3P+N", "Interruptor diferencial 3P+N"),
    "Disjoncteur différentiel 3P+N": ("RCBO 3P+N", "Interruptor automático diferencial 3P+N"),
    "Fusible": ("Fuse", "Fusible"),
    "Relais thermique 3P": ("Overload relay 3P", "Relé térmico 3P"),
    "Disjoncteur moteur 3P": ("Motor circuit breaker 3P", "Guardamotor 3P"),
    "Sectionneur 3P": ("Disconnector 3P", "Seccionador 3P"),
    "Bouton poussoir NO (marche)": ("NO push button (start)", "Pulsador NA (marcha)"),
    "Bouton poussoir NF (arrêt)": ("NC push button (stop)", "Pulsador NC (paro)"),
    "Arrêt d'urgence": ("Emergency stop", "Parada de emergencia"),
    "Fin de course NO": ("NO limit switch", "Final de carrera NA"),
    "Commutateur 2 positions": ("2-position selector switch", "Selector de 2 posiciones"),
    "Interrupteur simple": ("One-way switch", "Interruptor simple"),
    "Va-et-vient": ("Two-way switch", "Conmutador"),
    "Permutateur": ("Intermediate switch", "Conmutador de cruce"),
    "Bouton poussoir (télérupteur)": ("Push button (impulse relay)", "Pulsador (telerruptor)"),
    "Bobine de contacteur": ("Contactor coil", "Bobina de contactor"),
    "Bobine de relais": ("Relay coil", "Bobina de relé"),
    "Relais temporisé travail": ("On-delay timer relay", "Relé temporizado a la conexión"),
    "Relais temporisé repos": ("Off-delay timer relay", "Relé temporizado a la desconexión"),
    "Télérupteur (bobine)": ("Impulse relay (coil)", "Telerruptor (bobina)"),
    "Minuterie (bobine)": ("Staircase timer (coil)", "Minutero (bobina)"),
    "Contact NO (13-14)": ("NO contact (13-14)", "Contacto NA (13-14)"),
    "Contact NF (21-22)": ("NC contact (21-22)", "Contacto NC (21-22)"),
    "Contact inverseur (11-12-14)": ("Changeover contact (11-12-14)", "Contacto conmutado (11-12-14)"),
    "Contacts de puissance 3P": ("Power contacts 3P", "Contactos de potencia 3P"),
    "Contact thermique NF (95-96)": ("Overload NC contact (95-96)", "Contacto térmico NC (95-96)"),
    "Lampe": ("Lamp", "Lámpara"),
    "Voyant lumineux": ("Pilot light", "Piloto luminoso"),
    "Moteur triphasé": ("Three-phase motor", "Motor trifásico"),
    "Moteur monophasé": ("Single-phase motor", "Motor monofásico"),
    "Radiateur / résistance": ("Heater / resistor", "Radiador / resistencia"),
    "Sonnerie": ("Bell", "Timbre"),
    "Électrovanne": ("Solenoid valve", "Electroválvula"),
    "Prise de courant 2P+T": ("Socket outlet 2P+E", "Toma de corriente 2P+T"),
    "Renvoi folio suivant": ("Next-sheet link", "Reenvío a hoja siguiente"),
    "Renvoi folio précédent": ("Previous-sheet link", "Reenvío de hoja anterior"),
    "Renvoi de folio (ancien)": ("Sheet link (old)", "Reenvío de hoja (antiguo)"),

    # ------------------------------------------------------------ paramètres
    "Tension nominale (V)": ("Rated voltage (V)", "Tensión nominal (V)"),
    "Calibre (A)": ("Rating (A)", "Calibre (A)"),
    "Courbe": ("Curve", "Curva"),
    "Sensibilité (mA)": ("Sensitivity (mA)", "Sensibilidad (mA)"),
    "Réglage thermique (A)": ("Thermal setting (A)", "Ajuste térmico (A)"),
    "Temporisation (s)": ("Time delay (s)", "Temporización (s)"),
    "Tension primaire (V)": ("Primary voltage (V)", "Tensión primaria (V)"),
    "Tension secondaire (V)": ("Secondary voltage (V)", "Tensión secundaria (V)"),
    "Numéros": ("Numbers", "Números"),
    "Nom du renvoi": ("Link name", "Nombre del reenvío"),
    "Appareil branché (W)": ("Plugged-in appliance (W)", "Aparato conectado (W)"),
    # couleurs (valeurs enregistrées en français, affichées traduites)
    "vert": ("green", "verde"),
    "rouge": ("red", "rojo"),
    "orange": ("orange", "naranja"),
    "blanc": ("white", "blanco"),
    "bleu": ("blue", "azul"),
    "jaune": ("yellow", "amarillo"),
    "noir": ("black", "negro"),
    "marron": ("brown", "marrón"),
    "gris": ("grey", "gris"),
    "vert/jaune": ("green/yellow", "verde/amarillo"),
    "violet": ("violet", "violeta"),
}

T["DESSINER\n• Bibliothèque (à gauche) : clique sur un symbole puis clique sur le folio, ou fais-le glisser.\n• Fil (W) : clique sur une borne, à chaque coude, puis sur la borne d'arrivée.\n  Terminer sur un fil existant crée une jonction (point noir).\n• Sélection (S) : clic, Ctrl+clic, ou cadre. Glisse pour déplacer (les fils suivent).\n  Sur un fil sélectionné : glisse un segment pour le décaler, ou une extrémité pour la rebrancher.\n• Les appareils ne se chevauchent jamais (seuls les fils se croisent) : un symbole posé, collé ou déplacé\n  sur un autre va à la place libre la plus proche ou s'arrête contre lui.\n• R : pivoter · M : miroir · flèches : décaler · Suppr : effacer\n• Ctrl+C / Ctrl+X / Ctrl+V / Ctrl+D : copier, couper, coller, dupliquer\n• Ctrl+Z / Ctrl+Y : annuler / rétablir · molette : zoom · bouton du milieu : déplacer la vue · F : tout voir\n• Petits cercles rouges : bornes non raccordées.\n\nREPÈRES ET RENVOIS\n• Les contacts (catégorie « Contacts ») portent le même repère que leur bobine (ex. KM1).\n  Les références croisées s'affichent automatiquement sous la bobine et sous chaque contact.\n• Renvois de folio (comme QElectroTech) : un « Renvoi folio suivant » (le circuit part vers un autre folio) se lie à un seul « Renvoi folio précédent » (le circuit arrive d'un autre folio) portant le même nom ; ils sont reliés électriquement. Chacun affiche la position de l'autre (« → /2-1A », « ← /1-17C »). Un folio précédent posé prend automatiquement le nom du dernier folio suivant resté seul. Le sens se change dans les propriétés (« Sens »). Les anciens renvois sont convertis à l'ouverture.\n• Textes lisibles : repères, références croisées, numéros de fils et textes libres se placent tout seuls pour ne jamais se chevaucher ni recouvrir un symbole. Un texte éloigné de sa place est relié à son élément par un trait pointillé gris.\n• Double-clic sur une référence de folio en bleu (« /3.B2 », « → /2.C4 ») ou sur un renvoi : ouvre le folio visé et montre l'élément (bobine, contact ou renvoi correspondant).\n\nSIMULATION (F5)\n• Clique sur les boutons (maintenir), interrupteurs, sélecteurs, disjoncteurs, prises (brancher un appareil).\n• Clic sur une bobine = forçage (comme si un automate la commandait) ; nouveau clic pour la relâcher.\n• Couleurs : L1 marron, L2 noir, L3 gris, N bleu, PE vert/jaune, 24 V rouge/bleu foncé, hors tension gris clair.\n• Points animés = courant : JAUNES en alternatif (AC), ils font un va-et-vient sur place (50 Hz montrés au ralenti, décalés d'un tiers entre L1, L2 et L3) ; BLEUS en continu (DC, après une alimentation 24 V), ils avancent régulièrement du + vers le −.\n• Menu Simulation > « Montrer le sens réel des électrons » : les électrons vont du − vers le +, à l'inverse du sens conventionnel. Les erreurs clignotent en rouge et sont listées en bas.\n• Un disjoncteur déclenché se réarme d'un clic. Un appareil grillé se remplace d'un clic.\n\nOUTILS\n• F7 : vérifier le schéma · F8 : nomenclature et plan de bornes (export CSV)\n• Erreurs marquées 🔧 : sélectionne-la puis « Automatic Change » (ou double-clic) : le programme propose une correction, et l'applique sur le plan si tu acceptes. Ctrl+Z l'annule.\n• Fichier : export PDF de tous les folios, image PNG, impression.\n• Outils > Éditeur de symboles : crée tes propres symboles.\n\nQELECTROTECH\n• Fichier > Ouvrir accepte aussi les fichiers .qet (le fichier d'origine n'est jamais modifié).\n• Les dessins sont repris tels quels ; les symboles reconnus (bobines, contacts, boutons, voyants,\n  disjoncteurs, moteurs…) deviennent simulables. Les tensions des bobines sont déduites du circuit.\n• « Enregistrer » crée une copie .elec à côté du fichier .qet."] = (
    """DRAWING
• Library (left): click a symbol, then click on the sheet, or drag it there.
• Wire (W): click a terminal, then at each bend, then on the end terminal.
  Ending on an existing wire creates a junction (black dot).
• Select (S): click, Ctrl+click, or drag a box. Drag to move (wires follow).
  On a selected wire: drag a segment to shift it, or an end to reconnect it.
• Devices never overlap (only wires cross): a symbol placed, pasted or moved
  onto another goes to the nearest free spot or stops against it.
• R: rotate · M: mirror · arrows: nudge · Del: delete
• Ctrl+C / Ctrl+X / Ctrl+V / Ctrl+D: copy, cut, paste, duplicate
• Ctrl+Z / Ctrl+Y: undo / redo · wheel: zoom · middle button: pan · F: fit all
• Small red circles: unconnected terminals.

TAGS AND LINKS
• Contacts (“Contacts” category) carry the same tag as their coil (e.g. KM1).
  Cross-references appear automatically under the coil and under each contact.
• Sheet links (as in QElectroTech): a “Next-sheet link” (the circuit leaves for another sheet) pairs with a single “Previous-sheet link” (the circuit arrives from another sheet) with the same name; they are electrically connected. Each one shows the position of the other (“→ /2-1A”, “← /1-17C”). A newly placed previous-sheet link automatically takes the name of the last unpaired next-sheet link. The direction is changed in the properties (“Direction”). Old links are converted when the file is opened.
• Readable text: tags, cross-references, wire numbers and free texts place themselves so they never overlap each other or cover a symbol. A text moved away from its spot is linked to its element by a grey dotted line.
• Double-click a blue sheet reference (“/3.B2”, “→ /2.C4”) or a link: opens the target sheet and shows the element (matching coil, contact or link).

SIMULATION (F5)
• Click the buttons (hold), switches, selectors, breakers, sockets (plug in an appliance).
• Click a coil = force it (as if a PLC were driving it); click again to release it.
• Colours: L1 brown, L2 black, L3 grey, N blue, PE green/yellow, 24 V red/dark blue, de-energised light grey.
• Animated dots = current: YELLOW for AC, they move back and forth in place (50 Hz shown in slow motion, shifted by a third between L1, L2 and L3); BLUE for DC (after a 24 V power supply), they move steadily from + to −.
• Simulation menu > “Show the real electron direction”: electrons go from − to +, opposite to the conventional direction. Errors flash red and are listed at the bottom.
• A tripped breaker is reset with a click. A burnt-out device is replaced with a click.

TOOLS
• F7: check the diagram · F8: parts list and terminal plan (CSV export)
• Errors marked 🔧: select one, then “Automatic Change” (or double-click): the program suggests a fix and applies it to the diagram if you accept. Ctrl+Z undoes it.
• File: PDF export of all sheets, PNG image, printing.
• Tools > Symbol editor: create your own symbols.

QELECTROTECH
• File > Open also accepts .qet files (the original file is never modified).
• Drawings are kept as they are; recognised symbols (coils, contacts, buttons, pilot lights,
  breakers, motors…) become simulable. Coil voltages are deduced from the circuit.
• “Save” creates an .elec copy next to the .qet file.""",
    """DIBUJAR
• Biblioteca (a la izquierda): haz clic en un símbolo y luego en la hoja, o arrástralo.
• Cable (W): haz clic en una borne, en cada codo y luego en la borne de llegada.
  Terminar sobre un cable existente crea una unión (punto negro).
• Selección (S): clic, Ctrl+clic o recuadro. Arrastra para mover (los cables siguen).
  En un cable seleccionado: arrastra un tramo para desplazarlo, o un extremo para reconectarlo.
• Los aparatos nunca se superponen (solo se cruzan los cables): un símbolo colocado, pegado o movido
  sobre otro va al lugar libre más cercano o se detiene contra él.
• R: girar · M: espejo · flechas: desplazar · Supr: borrar
• Ctrl+C / Ctrl+X / Ctrl+V / Ctrl+D: copiar, cortar, pegar, duplicar
• Ctrl+Z / Ctrl+Y: deshacer / rehacer · rueda: zoom · botón central: mover la vista · F: ver todo
• Pequeños círculos rojos: bornes sin conectar.

REFERENCIAS Y REENVÍOS
• Los contactos (categoría «Contactos») llevan la misma referencia que su bobina (p. ej. KM1).
  Las referencias cruzadas aparecen automáticamente bajo la bobina y bajo cada contacto.
• Reenvíos de hoja (como en QElectroTech): un «Reenvío a hoja siguiente» (el circuito sale hacia otra hoja) se une a un único «Reenvío de hoja anterior» (el circuito llega de otra hoja) con el mismo nombre; están conectados eléctricamente. Cada uno muestra la posición del otro («→ /2-1A», «← /1-17C»). Un reenvío de hoja anterior recién colocado toma automáticamente el nombre del último reenvío a hoja siguiente que quedó solo. El sentido se cambia en las propiedades («Sentido»). Los reenvíos antiguos se convierten al abrir el archivo.
• Textos legibles: referencias, referencias cruzadas, números de cable y textos libres se colocan solos para no superponerse nunca ni tapar un símbolo. Un texto alejado de su sitio se une a su elemento con una línea de puntos gris.
• Doble clic en una referencia de hoja en azul («/3.B2», «→ /2.C4») o en un reenvío: abre la hoja de destino y muestra el elemento (bobina, contacto o reenvío correspondiente).

SIMULACIÓN (F5)
• Haz clic en los pulsadores (mantener), interruptores, selectores, interruptores automáticos, tomas (conectar un aparato).
• Clic en una bobina = forzado (como si la mandara un autómata); otro clic para soltarla.
• Colores: L1 marrón, L2 negro, L3 gris, N azul, PE verde/amarillo, 24 V rojo/azul oscuro, sin tensión gris claro.
• Puntos animados = corriente: AMARILLOS en alterna (AC), hacen un vaivén en el sitio (50 Hz mostrados a cámara lenta, desfasados un tercio entre L1, L2 y L3); AZULES en continua (DC, tras una fuente de 24 V), avanzan de forma regular de + a −.
• Menú Simulación > «Mostrar el sentido real de los electrones»: los electrones van de − a +, al revés que el sentido convencional. Los errores parpadean en rojo y se listan abajo.
• Un interruptor automático disparado se rearma con un clic. Un aparato quemado se sustituye con un clic.

HERRAMIENTAS
• F7: verificar el esquema · F8: lista de materiales y plano de bornes (exportación CSV)
• Errores marcados 🔧: selecciona uno y luego «Cambio automático» (o doble clic): el programa propone una corrección y la aplica en el plano si aceptas. Ctrl+Z la deshace.
• Archivo: exportación PDF de todas las hojas, imagen PNG, impresión.
• Herramientas > Editor de símbolos: crea tus propios símbolos.

QELECTROTECH
• Archivo > Abrir también acepta archivos .qet (el archivo original nunca se modifica).
• Los dibujos se conservan tal cual; los símbolos reconocidos (bobinas, contactos, pulsadores, pilotos,
  interruptores automáticos, motores…) pasan a ser simulables. Las tensiones de las bobinas se deducen del circuito.
• «Guardar» crea una copia .elec junto al archivo .qet.""")

# ---- 3P+N, feuilles, rotation
T.update({
    "Sectionneur 3P+N": ("Disconnector 3P+N", "Seccionador 3P+N"),
    "Contacteur 3P+N (contacts de puissance)": ("Contactor 3P+N (power contacts)",
                                                 "Contactor 3P+N (contactos de potencia)"),
    "Ajouter une nouvelle feuille (folio) à la fin du projet": ("Add a new sheet at the end of the project",
                                                                 "Añadir una hoja nueva al final del proyecto"),
    "Arrête la simulation (F5) pour ajouter une feuille.": ("Stop the simulation (F5) to add a sheet.",
                                                             "Detén la simulación (F5) para añadir una hoja."),
    "Arrête la simulation (F5) pour renommer une feuille.": ("Stop the simulation (F5) to rename a sheet.",
                                                              "Detén la simulación (F5) para renombrar una hoja."),
    "Renommer la feuille": ("Rename sheet", "Renombrar hoja"),
    "Supprimer la feuille": ("Delete sheet", "Eliminar hoja"),
    "Rotation": ("Rotation", "Rotación"),
    "Rotation actuelle": ("Current rotation", "Rotación actual"),
    "Tourner l'objet de 90° dans le sens antihoraire": ("Rotate the object 90° counter-clockwise",
                                                         "Girar el objeto 90° en sentido antihorario"),
    "Tourner l'objet de 90° dans le sens horaire (raccourci : R)": ("Rotate the object 90° clockwise (shortcut: R)",
                                                                     "Girar el objeto 90° en sentido horario (atajo: R)"),
})

T.update({
    "Alimentation 12 V continu": ("12 V DC power supply", "Fuente de alimentación 12 V CC"),
    "Alimentation 5 V continu": ("5 V DC power supply", "Fuente de alimentación 5 V CC"),
    "Disjoncteur 2P": ("Circuit breaker 2P", "Interruptor automático 2P"),
    "Interrupteur différentiel 3P": ("RCD 3P", "Interruptor diferencial 3P"),
    "Disjoncteur différentiel 3P": ("RCBO 3P", "Magnetotérmico diferencial 3P"),
    "Sectionneur 1P": ("Disconnector 1P", "Seccionador 1P"),
    "Sectionneur 1P+N": ("Disconnector 1P+N", "Seccionador 1P+N"),
    "Contacteur 1P+N (contacts de puissance)": ("Contactor 1P+N (power contacts)", "Contactor 1P+N (contactos de potencia)"),
    "Fin de course NF": ("Limit switch NC", "Final de carrera NC"),
    "Commutateur à clé": ("Key switch", "Conmutador de llave"),
    "Thermostat": ("Thermostat", "Termostato"),
    "Pressostat": ("Pressure switch", "Presostato"),
    "Interrupteur à flotteur": ("Float switch", "Interruptor de flotador"),
    "Détecteur de présence": ("Presence detector", "Detector de presencia"),
    "Interrupteur bipolaire": ("Double-pole switch", "Interruptor bipolar"),
    "Ventilateur": ("Fan", "Ventilador"),
    "Pompe": ("Pump", "Bomba"),
    "Chauffe-eau": ("Water heater", "Calentador de agua"),
    "Gyrophare": ("Beacon light", "Baliza giratoria"),
})

T["{0} ne reçoit que {1:.0f} V sur {2:g} V : il est branché en série avec un autre récepteur (une bobine ?). Branche-le en parallèle, directement entre la phase et le neutre, comme la bobine."] = (
    "{0} only receives {1:.0f} V out of {2:g} V: it is wired in series with another load (a coil?). Wire it in parallel, directly between phase and neutral, like the coil.",
    "{0} solo recibe {1:.0f} V de {2:g} V: está conectado en serie con otro receptor (¿una bobina?). Conéctalo en paralelo, directamente entre fase y neutro, como la bobina.")

T.update({
    "Catégorie d'emploi": ("Utilization category", "Categoría de empleo"),
    "Bobine": ("Coil", "Bobina"),
    "Bobine -{0} : {1} V": ("Coil -{0}: {1} V", "Bobina -{0}: {1} V"),
    "Aucune bobine liée (champ « Commandé par »)": ("No coil linked (“Controlled by” field)", "Ninguna bobina vinculada (campo «Controlado por»)"),
    "{0} : courant de {1:.1f} A supérieur à son calibre de {2:g} A (risque d'échauffement). Choisis un calibre plus grand.": (
        "{0}: current of {1:.1f} A exceeds its rating of {2:g} A (risk of overheating). Choose a larger rating.",
        "{0}: corriente de {1:.1f} A superior a su calibre de {2:g} A (riesgo de calentamiento). Elige un calibre mayor."),
})

_MEAS = {
    "Mesures": ("Measurements", "Mediciones"),
    "1. Multimètre": ("1. Multimeter", "1. Multímetro"),
    "Multimètre (simulation)": ("Multimeter (simulation)", "Multímetro (simulación)"),
    "Actif : un clic sur un fil ou une borne pose la pointe rouge (A), le clic suivant la pointe noire (B).": (
        "Active: a click on a wire or terminal places the red probe (A), the next click the black probe (B).",
        "Activo: un clic en un cable o borne coloca la punta roja (A), el siguiente la punta negra (B)."),
    "Clique sur un fil ou une borne : pointe rouge (A). Second clic : pointe noire (B). Un troisième clic recommence.": (
        "Click a wire or terminal: red probe (A). Second click: black probe (B). A third click starts over.",
        "Clic en un cable o borne: punta roja (A). Segundo clic: punta negra (B). Un tercer clic reinicia."),
    "Pointe rouge (A) : {0}": ("Red probe (A): {0}", "Punta roja (A): {0}"),
    "Pointe noire (B) : {0}": ("Black probe (B): {0}", "Punta negra (B): {0}"),
    "{0} — {1}": ("{0} — {1}", "{0} — {1}"),
    "Tension A–B : {0}": ("Voltage A–B: {0}", "Tensión A–B: {0}"),
    "Courant du fil en A : {0}": ("Current of wire at A: {0}", "Corriente del cable en A: {0}"),
    "Effacer les pointes": ("Clear probes", "Borrar puntas"),
    "Fixer sur le schéma": ("Pin on diagram", "Fijar en el esquema"),
    "Laisse la mesure affichée sur le schéma ; elle reste à jour pendant la simulation.": (
        "Keeps the measurement shown on the diagram; it stays up to date during the simulation.",
        "Deja la medición visible en el esquema; se mantiene actualizada durante la simulación."),
    "2. Étiquettes de mesure": ("2. Measurement labels", "2. Etiquetas de medición"),
    "Retirer": ("Remove", "Quitar"),
    "Tout retirer": ("Remove all", "Quitar todo"),
    "3. Info-bulle": ("3. Tooltip", "3. Globo de ayuda"),
    "Afficher tension et courant au survol d'un fil ou d'une borne": (
        "Show voltage and current when hovering a wire or terminal",
        "Mostrar tensión y corriente al pasar sobre un cable o borne"),
    "Tensions en valeur efficace (V) par rapport à la terre, courants en valeur efficace (A).": (
        "Voltages in RMS (V) relative to earth, currents in RMS (A).",
        "Tensiones en valor eficaz (V) respecto a tierra, corrientes en valor eficaz (A)."),
    "Fil {0}": ("Wire {0}", "Cable {0}"),
    "Fil": ("Wire", "Cable"),
    "Tension / terre : {0} {1}": ("Voltage to earth: {0} {1}", "Tensión a tierra: {0} {1}"),
    "Courant : {0}": ("Current: {0}", "Corriente: {0}"),
    "CC": ("DC", "CC"),
    "CA": ("AC", "CA"),
    "U {0} ↔ {1}": ("U {0} ↔ {1}", "U {0} ↔ {1}"),
    "I {0}": ("I {0}", "I {0}"),
    "Pose d'abord une pointe (clic sur un fil ou une borne en mode multimètre).": (
        "Place a probe first (click a wire or terminal in multimeter mode).",
        "Coloca primero una punta (clic en un cable o borne en modo multímetro)."),
}
for _k, _v in _MEAS.items():
    T.setdefault(_k, _v)

EN = {k: v[0] for k, v in T.items()}
ES = {k: v[1] for k, v in T.items()}
