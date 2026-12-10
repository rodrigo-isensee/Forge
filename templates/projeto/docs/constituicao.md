# Constituição do projeto

Princípios e portões que valem para toda decisão deste sistema. As **regras invioláveis** ficam no `CLAUDE.md` (fonte única); aqui só as referenciamos, sem copiar. O plano técnico de cada feature é conferido contra este documento antes de seguir.

## Princípios inegociáveis
<!-- 3 a 7 princípios, verificáveis. Ex.: "dado pessoal nunca sai sem registro de auditoria". -->
- Regras invioláveis do sistema: ver `CLAUDE.md`.
- 

## Portões de qualidade
<!-- O que precisa ser verdade para entregar. -->
- Comando de pronto verde (ver `CLAUDE.md`), code review e QA aprovados (`R-REVIEW`, `R-QA`).
- Contrato mudado (API, evento ou esquema entre camadas): o mesmo item entrega o mock do consumidor atualizado e o E2E de aceite rodando contra ele; sem isso, não está pronto (`R-QA`, skill `qa-testing`).
- Discovery com interface: painel ou protótipo de dado simulado só vai à validação com prova de coleta real ou de amostra anonimizada (origem, data, quantidade); sem ela, o painel é hipótese.
- 

## Governança
- Mudar esta constituição exige ADR e aprovação do usuário.
- Desvio pontual: registrado no plano técnico, com motivo e prazo.
