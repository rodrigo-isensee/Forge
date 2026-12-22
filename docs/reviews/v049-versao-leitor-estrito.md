---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-versao-leitor-estrito
commit: 2ca664dc94ad2d93b7424e765e2907428310df70
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-22
---
# Review: v049 (E1.3384), PR 1661, leitor estrito da sessão em curso (PR-1e1)

Escopo: diff `11c37902..2ca664dc`, 5 commits, 10 arquivos. Código em `bin/`: +90 em `bin/forge-check` e 1 linha trocada em `bin/forge-testes`, dentro do teto de 150 (H1). Um comportamento só.

- ci: 2ca664dc94ad2d93b7424e765e2907428310df70 verde
  - Run 51112041684: suíte 1 a 10, verificações longas, passos, instalação, teto de pulados e as 6 partes da mutação, todos `pass`; catraca (conferência) `pass`, e a `catraca` espera o rótulo do dono.
  - `bateria (pareceres)` caiu no passo "Publicações do PR", antes de conferir parecer: `gh: No server is currently available` (HTTP 503) e `commits do PR ilegíveis ou truncados; rode de novo (falha fechada)`. É falha de infraestrutura do GitHub, não do diff; `bateria` está vermelha no mesmo run. As duas são exceções do brief.
- Teste novo, rodado aqui: `python3 -m unittest tests.test_forge_check_sessao_em_curso` dá `Ran 30 tests`, `OK`.
- Mutantes: 48 declarados em 6 specs (8 por arquivo). `bin/forge-mutante --conferir` diz que os trechos estão no lugar. A execução não foi refeita aqui: quem a prova é o job de mutação do CI, verde nas 6 specs.

## Leitura contra o desenho
- **§1 item 4 (condição 6):** `sandbox_guarda_os_registros` exige `enabled` verdadeiro, `allowUnsandboxedCommands` falso e os dois registros no `denyWrite` da cópia principal. O `settings.local.json` que desliga, libera ou não se lê dá falso.
- **§3 (relógio):** o prazo usa só o relógio do sistema em UTC, com forma estrita, `em <= atras_desde <= hoje` e diferença menor que 2, constante. `FORGE_HOJE` e `TZ` no ambiente têm teste. O resíduo do cache em data local está no docstring e no corpo do PR.
- **§4 "PR-1e1":** os dois registros saem da mesma raiz, sem seguir link, só arquivo regular, até 4 KiB, fora do índice do git; `.forge`, `.forge/run` e `.claude` não podem ser link; o doutor não pode estar desligado; `consulta` e `falhou_em` têm de faltar no cache.
- **Falha fechada:** verdadeiro só sai com as três partes verdadeiras; toda exceção vira falso. O `except Exception` largo é adequado aqui e traz o motivo.
- **Sem chamador:** a busca em `bin/`, `hooks/` e `scripts/` acha só a definição (`bin/forge-check:13732`), e `test_a_guarda_nao_chama_a_prova` confirma que a guarda segue bloqueando. Não afrouxa.
- **Condição 2 (mesmo X.Y):** a falta está dita no docstring da função e no corpo do PR ("O que fica para o PR-1e2"). Sonda: com `ultima` 0.51.0 e cópia 0.50.0, a função dá verdadeiro, como o texto avisa.

## Achados
- A1 (recomendado) bin/forge-check:13678 · reproduzido: com `sandbox.excludedCommands: ["python3 *"]` no settings.json ou no settings.local.json, a prova dá True; comando excluído roda fora do sandbox, e o denyWrite não o alcança. Decidir no PR-1e2, antes de haver chamador.

## Parecer
Aprovado no head 2ca664dc. A função cumpre o que o desenho pede para o PR-1e1 e ninguém a chama.

O A1 não bloqueia: a condição 6 do desenho lista três exigências, todas cumpridas, e sem chamador não há efeito. Ele pesa no PR-1e2, que passa a confiar nesta prova. Sugestão: recusar `excludedCommands` não vazio nos dois arquivos ou aceitar o resíduo por escrito, com a segurança. O sandbox do próprio Forge usa essa chave para leituras do tmux, então a escolha precisa considerar uso legítimo.
