---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-adr-0019-publicacao
commit: 4703ce8d35b61cd229f6c88d937d29b1ad2a8c80
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049 (E1.1040, PR 1335, emenda CA da ADR 0019)

Gatilhos: CI e workflow, leitura da API do GitHub, autoria de parecer (só texto neste PR; o código vem nos PR-1 a PR-4).

## Resumo
Delta lido (base 45603a33, head 4703ce8d): `docs/adr/0019-parecer-como-status.md` (+30 -1) e `changelog.d/v049-adr-0019-publicacao.md` (+2). Nada em `docs/regras/`, `tests/config.json`, hooks, workflow nem código.

Fidelidade ao desenho `docs/arquitetura/catraca-aprovado-forjado.md` (pasta de controle) e à DECISÃO DO DONO de 2026-12-08 15:36 (D-1 = a): CA1 traz as barreiras de A1 a A7 (status da conta dona da base em lista positiva, nunca `HEAD_REPO` nem `github-actions[bot]`; `commit:` ancestral do head e fora da base efetiva; `target_url` no comentário deste PR; frontmatter igual ao do arquivo e ao ramo; sha256 da descrição = comentário relido = arquivo normalizado; contexto, pasta e `tipo:` pela lista fechada; autor e committer não lidos). CA2 mantém a fronteira espera × defeito do desenho e a leitura falha ou truncada falha fechada (A8: rc 1, nunca espera nem verde). CA3 é a ordem do portão do desenho; CA4 mantém o script sem token e o `env -u TOKEN_DE_LEITURA`; CA5 não antecipa a virada; CA6 é a transição do desenho. Critério de reversão e `reabre se` da D-1 iguais aos do desenho.

Afrouxa: não. A emenda só acrescenta condição ao job `pareceres` e um passo ao portão, e diz que até o PR do corte nada muda no CI nem nos portões; o parecer que reprova segue sem conferência (forjá-lo só prejudica quem forja). Reverter o PR-4 depois toca `tests/catraca.py` (`PROTEGIDOS`) e pede o rótulo do dono pela catraca `regras`, então a reversão não sai sem decisão do dono.

Citações conferidas na `develop` 45603a33: o texto "Sem `registros` (o CI), a autoria não se confere" em `bin/forge-check:3789`; `pareceres_que_nao_aprovam` em `tests/catraca.py:2423`; o precedente `parecer_publicado_nao_afrouxa` em `tests/catraca.py:1448`.

Suíte: CI do head revisado 4703ce8d todo verde (catraca, catraca (conferência), bateria (pareceres, passos, python 3.14, verificações longas), suíte 1/10 a 10/10, teto de pulados, instalação (python 3.14)). Rodados aqui, um por vez, com `FORGE_SUITE_PROCS=1`: `tests.test_changelog` (102 OK), `tests.test_forge.NotaSquashNaDevelop` (a classe que lê a ADR 0019) e `tests.test_forge.Neutralidade`, OK.

## Achados
- A1 (recomendado) docs/adr/0019-parecer-como-status.md:149 · CA1 não diz que o filtro pela conta dona vem antes de escolher o status mais novo (A5 do desenho, M1.2). não explorável: lido ao contrário, status de outra conta mais novo só deixa em espera ou defeito, nunca verde.
- A2 (recomendado) docs/adr/0019-parecer-como-status.md:155 · Limites omitem dois do desenho: o JSON vem do workflow da própria branch (evento pull_request; só a catraca regras barra a edição) e o check bateria/catraca forjável até a D-2. não explorável: ambos pedem rótulo do dono ou já existem hoje.

## Sondas

## Detalhe dos achados
A1. Evidência: `docs/adr/0019-parecer-como-status.md:149` ("status `parecer-<tipo>` mais novo do contexto entre os commits do PR, nestas condições: gravado pela conta dona"); o desenho diz "filtro pelo `creator` antes de escolher o mais novo (M1.2)". Caminho: nenhum que dê verde; a leitura errada só transforma em negação de serviço um status de outra conta, e outra conta com escrita de status é o bot por workflow editado (barrado pela catraca `regras`) ou a mesma conta. Severidade: informativa. Correção mínima: em CA1, "o mais novo do contexto entre os statuses da dona". Esforço P. Dono: `software-architect`; o `qa-engineer` o cobre no mutante "mais novo trocado por qualquer" e no A5 do PR-1.

A2. Evidência: `docs/adr/0019-parecer-como-status.md:155` lista três limites; a tabela "O que fica fora do CI" do desenho tem mais dois: (1) PR que edita o próprio `ci.yml` para pular o job ou forjar o JSON de `--publicacoes`; (2) status `bateria` ou `catraca` gravado por `POST statuses` com o nome do check exigido, fechado só pela D-2 (fonte do check presa ao app GitHub Actions no ruleset, ainda sem decisão). Caminho: (1) pede o rótulo `afrouxa-regra` do dono em `.github/workflows/`; (2) é anterior a esta emenda e não muda com ela. Severidade: baixa. Correção mínima: uma frase nos "Limites que ficam" citando os dois e a D-2. Esforço P. Dono: `software-architect`; o PR-2 deve tratar o JSON como entrada não confiável (`json_raso`, teto de páginas), como o desenho pede, e essa revisão fica com este papel no PR-2.

## Riscos aceitos e ferramentas
Nenhum risco aceito neste parecer. Ferramentas: leitura estática, `git diff`, `gh api` (check runs do head), testes do Forge afetados pelo delta. Sem segredo no delta (só texto de ADR e changelog). gitleaks e zizmor não se aplicam a um delta só de texto.
