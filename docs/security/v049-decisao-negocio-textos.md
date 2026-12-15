---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-negocio-textos
commit: b51062d3bd5bcc73e611ee219bc913efa1b1b912
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049, decisão de negócio só com o dono, corte 1 (PR 1505)

Etapa E1.2287. Diff lido inteiro: base 19fda473 até b51062d3 (2 commits, 18 arquivos, só texto, testes e eval; zero código de ferramenta ou hook).

## Gatilhos
Gatilhos: controles do Forge (`docs/regras/`), dados pessoais (LGPD, pelo texto da `R-SEGURANCA` e da skill de segurança)

## Afrouxamento aprovado e o que foi conferido
Decisões do dono de 2026-12-14 23:38 no pedido: (1) "sugestão de privacidade sem ataque vira pergunta ao dono"; (2) "tirar 'sugestão de revisor vira cartão' dos textos do time".

- `docs/regras/R-SEGURANCA.md:15`: o único afrouxamento de `R-SEGURANCA` é a frase "Privacidade sem ataque: `(negocio)`". O bloqueante continua exigindo gatilho com caminho de ataque, e dados pessoais seguem como gatilho (linha 12). O achado com ataque real não muda de classe. O recomendado técnico ainda volta e é corrigido antes do merge, e a exceção `não explorável:` continua igual. O texto é um pouco mais largo que a decisão (ver A1).
- A troca de "Sempre com evidência" por "Com evidência" na mesma linha não muda o sentido: a evidência com o caminho de ataque continua exigida.
- `docs/regras/R-REVIEW.md:14-15`: o bloqueio segue igual. Recomendado de segurança é corrigido antes do merge, e "promover pede `critério mudou:`" continua. A linha nova endurece a regra: negócio já presente no diff é `bloqueante`. A citação do ID removida na linha 14 continua na linha 12.
- `docs/regras/R-QA.md`: bug bloqueante, crítico ou alto continua bloqueando. O parêntese "(review e CI bastam)" saiu, mas o review continua obrigatório pela `R-REVIEW` e o CI pela `R-FLUXO`, então nada afrouxa. Entra só a classe `(negocio)`.
- `docs/regras/R-DECISAO.md`: o que vai ao dono cresce. O teste de bloqueante deixa de valer para todo negócio ("na dúvida, é"), não só para fato declarado. Isso endurece a regra.
- Agentes e skills: `jarvis.md` passo 6, `tech-lead.md`, `qa-engineer.md`, `devops-engineer.md` e `trabalho-em-paralelo` passam a citar a regra em vez de repetir o destino do recomendado. `kanban-scrum` perde a frase "recomendado conta como médio". Tudo isso está na seção 3.5 do desenho e na decisão (2). Os testes trocados (`tests/test_achado_teto_doc.py`, `tests/test_jarvis_nucleo.py`) passam a guardar a regra. O destino do recomendado de segurança continua guardado em `R-REVIEW`, em `R-SEGURANCA` (incluindo o `não explorável:`) e em `agents/security-engineer.md`, pelo dicionário `CARTAO`.
- `skills/cyber-security/SKILL.md:28`: a minimização se mantém. Quem decide passa a ser o dono, como na decisão (1).
- Invariantes: `tests/config.json` está idêntico à base, e todos os padrões de `invariantes` casam na árvore do head (0 ausentes, conferido por expressão regular).
- Catraca: o vermelho vem só do teste renomeado e dos dois valores esperados trocados (log do run 49460717271). As três mudanças seguem a decisão (2), e o rótulo cobre o PR inteiro.
- Mutantes: os da spec `tests/mutantes/v048-nucleo-texto.json` mudaram de guarda de "vira cartão nas ideias" para "segue a regra" nos dois agentes. O CI rodou a spec do diff com sucesso.

## Achados
- A1 (recomendado) docs/regras/R-SEGURANCA.md:15 · "Privacidade sem ataque: `(negocio)`" cobre também a mudança já no diff, e a decisão do dono só cobre a sugestão. Lida sozinha, a regra deixa o diff seguir com pergunta. Corrigir: "Sugestão de privacidade sem ataque: `(negocio)` (`R-REVIEW`)."

## Sondas

## Detalhe dos achados
A1:
- Evidência: `docs/regras/R-SEGURANCA.md:15` diz "Privacidade sem ataque: `(negocio)`.", e `docs/regras/R-REVIEW.md:15` diz "já no diff, `bloqueante`". O desenho (3.2 e 3.3) e a decisão do dono falam de "sugestão".
- Caminho: o revisor de segurança lê só a regra dele e classifica como pergunta, sem barrar, uma mudança do diff que expõe ou retém dado pessoal sem ataque. Antes, isso era recomendado corrigido antes do merge. O review, pela `R-REVIEW`, ainda bloqueia, então não há escape sozinho. É uma ambiguidade de texto num controle.
- Severidade: baixa. Correção mínima: a palavra "Sugestão" e a citação `R-REVIEW` na frase. Esforço: P. Dono: `tech-lead` (autor da E1.2269).

## Riscos aceitos e ferramentas
Sem risco aceito. O afrouxamento de `R-SEGURANCA` é decisão do dono (2026-12-14 23:38) e falta o rótulo `afrouxa-regra`, que é do dono. CI do head b51062d3: suíte 10/10, instalação, mutação da spec do diff, bateria (pareceres, passos, verificações longas) e árvore provada, tudo verde. Vermelho só a catraca (falta o rótulo) e pendente só a bateria (espera o parecer). Rodados localmente: as 3 classes novas de eval, `tests.test_achado_teto_doc` e `tests.test_jarvis_nucleo.VoltaRetomadaEAceiteEmParalelo` (27 testes, OK). Ferramentas: leitura estática do diff e conferência das invariantes. A varredura de segredos não se aplica (diff só de texto, sem forma de chave).
