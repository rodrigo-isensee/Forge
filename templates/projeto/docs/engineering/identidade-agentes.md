# Identidade dos agentes neste projeto

Nota para o dono. O guia completo está na fábrica: `docs/identidade-agentes.md` (conta de robô ou GitHub App com escopo mínimo; `workflow` só sob pedido; como trocar o token; o que muda na proteção de branch).

Resumo: os agentes não devem usar a sua conta pessoal. Use uma identidade separada, sem administração, com token curto e só deste repositório, guardado fora do repositório e fora do alcance do agente. Arquivos de `.github/workflows/` seguem pelo envio do dono. Quem troca o token e mexe na proteção é o dono (`R-CONFORMIDADE`); o time só propõe.

Estado deste projeto (o dono preenche): identidade dos agentes = `<robô | App | ainda a conta do dono>`; token vence em `<data>`.
