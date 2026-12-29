---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-textos-do-revisor
commit: c5522603a813854ecbfc87e2281709c5777cc90b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052-textos-do-revisor (PR 1943, E900.693)

Parecer sobre o PR inteiro, da base `36993664` ao head `c5522603`: dois textos e o fragmento do changelog. Nenhum código, hook, regra, workflow nem `tests/config.json` no diff. Aprovado, sem achado.

afrouxamento real: não. Nenhum arquivo de `PROTEGIDOS` (`tests/catraca.py:48`) muda, nenhum limite, portão ou proibição sai do papel, e as três frases novas não dispensam parecer nem check.

- ci: c5522603a813854ecbfc87e2281709c5777cc90b verde

## Gatilhos
Gatilhos: nenhum

O review foi pedido pelo brief, por tocar texto que orienta o papel que integra e os que dão parecer.

## Detalhe dos achados
Sem achado. O que foi conferido:

- **Os 11 trechos encurtados de `agents/tech-lead.md`, um a um contra a base:**
  1. Abertura: sai só "Seu papel".
  2. Code review: "Leia" e "cite" no lugar da terceira pessoa; seguem o alcance pelo diff e o "sem refazê-las".
  3. Fechamento: sai "Ele"; seguem as três negativas (portão, rótulo e main).
  4. Correção antes dos portões: sai só a palavra "skill"; segue o "nunca após o último parecer".
  5. PR em rascunho: "marque-o"; segue a ordem push, pareceres aprovados no head e só então pronto.
  6. Espera de PR: "até" no lugar de "sai em"; segue o "nunca só pelos checks".
  7. Título "No Forge": sai só "repositório".
  8. Versão: "ela" é a `develop`; seguem os 20 itens e o merge na `main` pelo usuário.
  9. Limites, pareceres de outros papéis: "cite-os"; segue o "sem refazer".
  10. Limites, implementação: saem "revisa, orienta e faz", já ditos nas responsabilidades; segue o máximo de ajuste trivial, e a lógica volta ao autor.
  11. Melhoria de fábrica: sai só a palavra "skill".
- **CI vermelho por causa fora do diff (`skills/checagem-do-brief/por-tema.md:9`):** falha fechado. Sem parecer gravado, o portão não passa, e o check volta ao autor. O aprovado continua a exigir a linha do CI verde.
- **Fechamento de PR que muda `bin/forge-check` (`agents/tech-lead.md:35`):** é o que `bin/forge-fechar:758` já cobra, com a mesma saída na mensagem. O portão roda com o verificador da `develop`, não com o da branch em revisão.
- **Pasta do `forge-mutante` (`skills/checagem-do-brief/por-tema.md`, "Abertura de PR"):** a ferramenta não tem opção de pasta (`bin/forge-mutante:2039`) e parte da pasta atual (`bin/forge-mutante:2082`). A exigência de cobertura sem pendência antes do envio não muda.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e do código citado; `tests/test_jarvis_nucleo.py` e `tests/test_modelos_citados.py` rodados no head, 50 testes verdes. Suíte e mutação são as do CI. Nenhuma varredura de segredos foi rodada à mão; na leitura do diff inteiro não apareceu segredo.
