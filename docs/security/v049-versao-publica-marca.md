---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-versao-publica-marca
commit: 9d9050ca33da15b6a2b1afa50b6b293bc68b6d7d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-22
---
# Review de segurança: v049, PR 1652 (marca `sem-guarda/vX.Y.Z` no `release.yml`, ADR 0021), volta 1

Gatilhos: pipeline de release (workflow com `contents: write`), controle que dispensa a guarda de versão nos projetos.

Delta lido (`forge-check parecer delta`, `1dbe5d49c..9d9050ca3`): no domínio, só `.github/workflows/release.yml:74-77` e `:83-84`; fora, `tests/test_ci_workflow.py` (classe `MarcaSemGuardaExecutada`) e `tests/mutantes/v049-versao-publica-marca-2.json`, lidos por serem o teste dos achados. A rodada anterior fica no git (parecer reprovado em `1dbe5d49c`).

## Estado dos achados anteriores
- A1 (bloqueante): corrigido. `release.yml:75-77` confere `refs/tags/sem-guarda/$tag` logo depois do `gh release create` (`:73`) e antes de todo `exit 0` de "sem marca", e sai com `exit 1`. Sonda: a S1 anterior, rodada de novo (passo `:63-87`), dá rc=1 POST=0 nos dez casos; com git real, ref leve, ref anotada e ref anotada com "Guarda: sim" dão rc=1 POST=0.
- A2 (recomendado): corrigido. `:84` junta `$tag` à lista, ordena com `sort -V` e o `awk` pega a linha anterior à de `$tag`, como `tag_anterior` do `bin/forge-changelog`. A regex da versão (`:80`) vem antes, então o `awk -v` não recebe barra invertida.
- A3 (recomendado, não explorável): segue aberto e foi para as ideias, como permite a marca `não explorável:` (`R-SEGURANCA`).
- A4 (recomendado): corrigido. Os 8 testes de `MarcaSemGuardaExecutada` (`tests/test_ci_workflow.py:786-888`) rodam o `run` extraído com git real e `gh` falso: (a) a (e) e CRLF, cabe rc 1 e rc 2, sem tag anterior, marca já existente, POST recusado e escolha da anterior. Rodados aqui: 13 testes, OK.

## Conferido no delta e sem achado
Sonda 2 (`sonda2.sh`, git real, 20 casos), pedida no brief:
- `awk` com a tag atual ausente da lista (o caso normal, porque `:65` já saiu se ela existia): ela entra pelo `echo` e acha a anterior. Com `v0.99.0`, `v0.51.1` e `v1.0.0` acima da atual, a anterior é `v0.50.4`. Sem tag menor, ou sem nenhuma tag, sai pelo `exit 0` de `:85` sem medir.
- Versões iguais: a regex de `:84` recusa zero à esquerda, então nenhum par de nomes distintos tem o mesmo valor (`v0.051.0`, `v00.50.9` e `v0.50.09` ficam fora). Se a atual aparecer duplicada, `sort -V` junta as cópias e o `awk` para na primeira. `v0.51.0-rc1` e `v0.51.0.1` ficam fora pela regex, e `v0.50.10` vem antes de `v0.50.9`, na ordem numérica.
- Conferência da ref: nome exato em `refs/tags/`. Os nomes parecidos `sem-guarda/v0.51.0.1`, `sem-guarda/v0.51.00`, `xsem-guarda/v0.51.0`, `sem-guarda-v0.51.0` e `sem-guarda/v0.51.0-rc1` não barram, o que é correto: o leitor exige nome idêntico (ADR 0021 item 1) e o `POST` cria a ref exata. A ref anotada barra igual à leve. O checkout com `fetch-depth: 0` traz `refs/tags/*`.
- Fail-closed: `exit 1` antes do POST. Nada no delta tem `${{ }}`, e o job segue só com `contents: write`. O verificador de shell no `run` extraído (`:63-87`) deu rc 0.

Fora dos achados: a conferência de `:75` lê as tags do checkout. Uma marca criada à mão entre o checkout e o passo, ou junto com uma tag `vX` forjada (que cai no `exit 0` de `:66`), exige escrita de tag e é a V1.1h, risco aceito na ADR 0021 item 5. O `POST` (`:87`) continua barrando a ref já existente na corrida.

## Achados
- A3 (recomendado) .github/workflows/release.yml:87 · não explorável: só com escrita de tag na janela entre o checkout e o gh release create (V1.1h); se a tag vX já existir no remoto, a release fica nela e a marca vai a GITHUB_SHA, noutro sha. Foi para as ideias.

## Sondas

## Riscos aceitos e ferramentas
V1.1h segue risco aceito na ADR 0021 item 5 até a regra de tag do dono. Com o `:84` corrigido, uma `v*` forjada acima da atual não encolhe mais o diff. Uma `v*` forjada entre a anterior e a atual, num commit recente, ainda encolhe, e isso exige o mesmo ator da V1.1h. Quando o dono escrever a regra de tag, ela deve cobrir `v*` além de `sem-guarda/*`. Esta frase não entrou na ADR e fica de nota ao dono, sem cartão.

Ferramentas: o verificador de shell no `run` extraído deu rc 0. Faltaram no ambiente `actionlint`, `zizmor` e `gitleaks` (lacuna; não instalados, `R-CUSTO`). CI do head `9d9050ca3` lido em 2026-12-22: tudo verde (suíte 10/10, bateria, mutação dos dois JSON, instalação), fora `pareceres`, `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer ou o rótulo.
