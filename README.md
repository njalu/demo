# Orlo · demo di un catalogo editoriale

Sito vetrina statico per una boutique immaginaria. La home, il catalogo, le news e le pagine di dettaglio vengono generate da file JSON. Pages CMS fornisce i form per modificarli.

## 1. Prova il sito sul Mac

Dalla cartella `orlo-demo`, con Python 3.10 o successivo:

```bash
python3 build.py
python3 -m http.server 8000 --directory dist
```

Apri [localhost:8000](http://localhost:8000). Il progetto non richiede librerie Python o pacchetti npm. Ogni volta che modifichi i dati in locale, rilancia `python3 build.py`.

## 2. Pubblica il progetto su GitHub Pages

1. Crea un repository GitHub e carica il contenuto della cartella `orlo-demo` alla radice del branch `main`. Assicurati di includere anche `.pages.yml` e la cartella nascosta `.github`. Puoi usare Git o GitHub Desktop. La cartella `dist` viene generata durante la pubblicazione.
2. In **Settings → Pages**, imposta **Source → GitHub Actions**.
3. Nella scheda **Actions**, esegui il workflow **Pubblica su GitHub Pages** con **Run workflow**. Usa il link di pubblicazione mostrato dal job `deploy`. I salvataggi successivi su `main` avviano lo stesso workflow.

## 3. Collega Pages CMS

1. Accedi con GitHub su [app.pagescms.org](https://app.pagescms.org).
2. Installa la GitHub App selezionando **Only select repositories** e autorizza il solo repository della demo.
3. Apri il repository e il branch `main`. Pages CMS legge il file `.pages.yml` e mostra **Prodotti**, **News** e **Home**. Le immagini si caricano in `public/media`.
4. Crea un prodotto, seleziona **Visibile sul sito** e **In evidenza in home**, poi salva. Dopo il completamento del workflow controlla il suo dettaglio, il catalogo e la home.
5. Crea una news visibile e cambia il banner della home. Verifica gli aggiornamenti pubblicati.
6. In **Collaborators → Invite collaborator**, invita il negoziante all’indirizzo con cui accederà. L’editor può usare il link nell’email senza un account GitHub.

La demo usa un unico repository per rendere facile la prova. Per un progetto con codice o automazioni da isolare, puoi spostare JSON e media in un repository di contenuti dedicato e configurare la build perché li legga da lì.

## Regole di pubblicazione

| Sezione | Regola |
|---|---|
| Banner | Titolo, testo e foto si leggono da `content/home.json`. L’avviso appare quando è compilato. |
| In vetrina | Mostra fino a tre prodotti visibili contrassegnati come **In evidenza**, dal più recente. Se nessuno è in evidenza, usa i tre prodotti visibili più recenti. |
| News in home | Mostra fino a tre news visibili, ordinate dalla più recente. |
| Catalogo e archivio news | Una pagina per ogni voce visibile e una pagina di elenco per ogni raccolta. |
| URL | Deriva dal nome del file, ad esempio `prodotti/cappotto-duna/`. Cambiare il titolo non cambia l’URL. |
| Visibilità | Disattivando **Visibile sul sito**, la voce viene rimossa dalla prossima pubblicazione. Il file resta nel repository. In un repository pubblico, anche i file con visibilità disattivata sono consultabili su GitHub. |

Pages CMS salva i contenuti. La build combina i dati con i template, genera il nuovo HTML in `dist` e GitHub Pages lo pubblica. Il browser riceve le pagine complete, incluse liste e schede. L’opzione di visibilità governa la pubblicazione sul sito e non è un flusso di approvazione o un timer.

## Riferimenti

- [Collegare Pages CMS a un repository](https://pagescms.org/docs/quick-start/)
- [Configurazione di Pages CMS](https://pagescms.org/docs/reference/)
- [Workflow di pubblicazione GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)
