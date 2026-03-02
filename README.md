# Coassemble Course Agent

Script Python per inviare un corso a Coassemble con l'endpoint `POST /api/courses`.

## Requisiti

- Python 3.10+
- Nessuna dipendenza esterna (usa solo la standard library)

## Autenticazione Coassemble

Questo script usa il formato richiesto da Coassemble:

```text
Authorization: COASSEMBLE-V1-SHA256 UserId=<USER_ID>, UserToken=<USER_TOKEN>
```

Puoi passare le credenziali in due modi:

1. Header completo: `--auth-header` oppure `COASSEMBLE_AUTH_HEADER`
2. Parti separate: `--user-id` + `--user-token` oppure `COASSEMBLE_USER_ID` + `COASSEMBLE_USER_TOKEN`

## Uso rapido

1. Imposta le variabili ambiente:

```bash
export COASSEMBLE_USER_ID="<il_tuo_user_id>"
export COASSEMBLE_USER_TOKEN="<il_tuo_user_token>"
```

2. Prepara un JSON con il payload del corso (esempio: `payload_esempio.json`).

3. Esegui lo script:

```bash
python course_agent.py --payload payload_esempio.json
```

## Opzioni utili

```bash
python course_agent.py \
  --payload payload_esempio.json \
  --user-id "$COASSEMBLE_USER_ID" \
  --user-token "$COASSEMBLE_USER_TOKEN" \
  --base-url "https://developers.coassemble.com" \
  --timeout 30
```

## Note

- In caso di errore API, stampa status code e body di risposta.
- Adatta i campi del payload in base allo schema richiesto dal tuo account/API.
