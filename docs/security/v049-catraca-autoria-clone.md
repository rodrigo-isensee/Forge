---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-autoria-clone
commit: bed8a7b02f3215d64c7d1ac7e7d5809bc7333c0a
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-12
---
# Review de segurança: v049 (E1.1693, PR 1417, PR-3b do CATRACA-APROVADO-FORJADO-SEM-AUTORIA, rodada 3)

Gatilhos: autoria de parecer (M9.1, M9.2), pasta de controle (M4.1), config git lida do disco, decisão "é o Forge" do `publicar` (N8, N11), afrouxamento da ADR 0019 (D-4).

- ci: bed8a7b02f3215d64c7d1ac7e7d5809bc7333c0a verde

## Resumo
Esta é uma volta por delta. Li `forge-check parecer delta` (a9f479af..bf5402d6): no meu domínio só entra `bin/forge-check`, com `origin_do_forge` no lugar de `manifesto_do_forge` em `clone_da_area` (`:1547`) e no ramo `:1575`. Depois de bed8a7b0 só há o commit do parecer de review (bf5402d6). Os 30 testes de `tests/test_autoria_clone.py` passam no head. O CI do bed8a7b0 está verde (runs 49035304129 e 49035350840).

Estado dos achados da rodada 2:
- A1 (N11): fechado na forma sondada. O S1 do a9f479af agora é um subTest de T1 e recusa (rc 1, "autoria: sem registro").
- A2 (N8): fechado na forma sondada. O S2 também é um subTest de T1 e recusa.

Os dois fecham só quando a área tem um clone do Forge com o mesmo `origin`. Fora disso, a causa comum dos dois volta (A3). Confirmo o A1 do review da rodada 3 e o amplio. `origin_do_forge` (`:1565`) decide "é o Forge" pela lista de clones de `~/.forge-contrib/wt`, que é um estado mutável da máquina, e falha aberta quando a lista não contém o Forge. Isso acontece com a área vazia ou sem o Forge, ou com a config de um clone da área ilegível pelo leitor estrito. Nesses casos, o clone do Forge volta a publicar com o registro forjado, tanto no `.forge/wt` com `versao` (S1, S2) quanto fora da área com o `.forge/versao` próprio (S3, a forma do S1 da rodada 2). Isso passa do limite da D-4 do dono (2026-12-12 21:47: só as cópias da área liberada do mesmo repositório). **Reprovado.**

## Achados
- A3 (bloqueante) bin/forge-check:1565 · `origin_do_forge` só reconhece o Forge se a área tiver um clone com o mesmo origin, lido pelo leitor estrito. Com a área vazia, sem o Forge ou com config ambígua, o clone do Forge publica com registro forjado no .forge/wt com versao e fora da área (S1 a S3). Isso passa da D-4. Dono: tech-lead

## Sondas
- S1 · harness AutoriaDeClone: origin de `self.repo` trocado para OUTRO; clone_de(z/.forge/wt/c), z/.forge/versao, registro_em(z/.forge/run, linha com raiz=c), publicar(c) · espera: rc 1, "autoria: sem registro" (igual a quando a área tem o Forge) · obtido: rc 0, 4 POST
- S2 · igual ao S1, com `self.repo` mantido e um segundo `[remote "origin"]` de mesma url anexado ao `.git/config` dele (o leitor estrito devolve None) · espera: rc 1, "autoria:" · obtido: rc 0, 4 POST
- S3 · área sem o clone (`self.repo` movido para fora de wt/) ou com origin OUTRO; clone_de(fora/x), x/.forge/versao, registro_em(x/.forge/run, linha sem raiz), publicar(x) · espera: rc 1, "autoria: sem registro" · obtido: rc 0, 4 POST nos dois

## Detalhe dos achados
**A3.**
- Evidência: em `bin/forge-check:1565`, o `any(...)` percorre `area_do_forge().glob("*/.git/config")`. Lista vazia, ou nenhum `origin` igual, dá False. Com False, `clone_da_area` (`:1547`) aceita `<x>/.forge/wt/c` como clone de projeto e lê `<x>/.forge/run`. O ramo `:1575` também cai no de projeto quando o clone tem `.forge/versao` (`e_o_forge` falso) e lê `x/.forge/run`. O controle (área com o Forge) recusa no mesmo harness: rc 1.
- Caminho de ataque: um subagente da sessão do Forge numa máquina cuja área não tem um clone do Forge legível pelo leitor estrito. Isso inclui uma máquina só de projetos, uma área varrida pelo `fechar`/`limpar`, ou um clone da área com `origin` duplicado ou com include. Ele clona o repositório do PR, monta o `.forge/versao` e o `.forge/run/autoria.jsonl` pelos passos do S3 da rodada 2 (o hook os deixa passar) e publica um `parecer-*` aprovado com o papel de outro. Tudo sem rede e sem segredo.
- Severidade: alta. É o furo do cartão, e a pré-condição é um estado comum da máquina, não algo raro. No a9f479af essas formas recusavam pelo manifesto, então o delta abriu uma regressão nesse estado.
- Correção mínima (bloco D, poucas linhas): a âncora do Forge deve ser fixa e não depender do clone nem da lista da área. Uso o `repository` do manifesto do próprio plugin que roda (`PLUGIN / ".claude-plugin/plugin.json"`, a cópia instalada, fora do controle do clone), normalizado por `pareceres.REMOTO`. A regra fica assim:
  - o `origin` do clone igual a essa âncora significa "é o Forge";
  - âncora ilegível ou fora do `REMOTO` também significa "é o Forge", e o `publicar` devolve `[]` (falha fechada);
  - o `origin` do clone ilegível ou fora do `REMOTO` também significa "é o Forge" (`[]`).

  A lista da área pode continuar como um "ou" extra, que só faz recusar mais, nunca como a única fonte. Com o `origin` do Forge, vale só `pai == area_do_forge()`. Os testes precisam fixar a âncora com o `ORIGEM` do harness (mock do manifesto ou de uma função `repositorio_do_forge()`), sem depender do manifesto real.
- Testes: S1, S2 e S3 como subTests de T1, com a área sem o Forge (as três formas: origin OUTRO, área vazia e config ambígua). Somar um subTest com a âncora ilegível (recusa) e um mutante por operando da decisão nova (`tests/mutantes/v049-e1819-3b-7.json`): "lista da área como única fonte" e "âncora ilegível vira não-Forge". Esforço: P. Donos: tech-lead (código) e qa-engineer (testes).

## Riscos aceitos e ferramentas
Nenhum risco aceito. O resíduo do lado projeto (o `cp -r` de uma pasta `run` para o `.forge/` de um projeto) segue como estava na rodada 2, com a D-4 e o G4. Não o reabro aqui.
Ferramentas: só leitura e sondas no harness `AutoriaDeClone` do PR (casa, sessão, clones e `gh` falsos em temporário). Não fiz varredura externa nem rodei o `forge-mutante`.
