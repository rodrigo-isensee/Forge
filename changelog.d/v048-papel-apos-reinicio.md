### Corrigido
- hooks vigia e decisao: o agent_type do SessionStart fica gravado por session_id em .forge/run/papeis.json, e o Stop da mesma sessão sem agent_type (resume, compact) o lê; a sessão aberta com --agent forge:jarvis volta a receber o aviso do time parado e o R-DECISAO depois do reinício, e a aberta sem --agent segue calada (v048 E14.271, M2-PAPEL-APOS-REINICIO).
