---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-ln-objetos-git-escrita
commit: 80a81f6f2482b7465cad38fb46b26dfee6e5aa24
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048-ln-objetos-git-escrita (E14.1218, PR 1124, 1ª rodada)

- ci: 80a81f6f2482b7465cad38fb46b26dfee6e5aa24 verde

CI do PR #1124 no head 80a81f6f (run 46756688457): suíte 1 a 10 de 10 (python 3.12), teto de pulados, instalação, python 3.14, verificações longas, passos, pareceres e árvore já provada, todos pass. Só `bateria` e `catraca (espera rótulo)` pendem, como esperado.

## Achados
- A1 (recomendado) hooks/conformidade.py:2180 · `cd "$(git rev-parse --git-dir)" && ln objects/ab/<obj> h` sai rc 0 (livre): a origem relativa após o cd opaco não é lida. Sonda reproduzida; fora da lista do PR e não criado pelo diff. `cd .git && ln …` já recusa. Vira cartão.

## Critério → teste → resultado
O PR não tem `CA-n`; as obrigações são os caminhos do corpo do PR e a regra `R-SEGURANCA` (A2 do #1108).

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| link com origem em objects pelo rev-parse (4 formas de `--git-dir`/`--git-common-dir`/`--absolute-git-dir`/crase × `ln`, `-s`, `-f`, `-sf`, `-P`, `cp -l`, `cp -s`) | `test_link_para_objeto_pelo_rev_parse_recusa` | origem em `.git/objects/` | passou |
| curinga (`c*`, `*/*`, `o?jects`, `ob*`), variável da linha | idem | falha fechada | passou |
| `link` (coreutils) | `test_link_pelo_comando_link_recusa` | comando novo | passou |
| `os.link` e `hardlink_to` em `python -c` | `test_link_pelo_python_recusa` | escrita no texto | passou |
| controle: `cp`, `install`, `cat`, `ln -s …/HEAD` livres | `test_copia_e_link_fora_dos_objetos_seguem_livres` | leitura/cópia e outras pastas do `.git` | passou |

Todos os caminhos "livres (furo)" da lista do autor têm teste; os "já barrados" não ganham teste novo (sem mudança), exceto os cobertos por M4/L1-L3.

## Vermelho antes do verde
`bin/forge-testes --vermelho origin/develop --modulos tests.test_doutor_objetos_vazios`:
```
vermelho: base=e0e251db049e head=80a81f6f2482 módulos=test_doutor_objetos_vazios (restrito por --modulos)
revertidos à base: changelog.d/v048-ln-objetos-git-escrita.md, hooks/conformidade.py
test_link_para_objeto_pelo_rev_parse_recusa · H=ok · B=falha · prova (asserção)
test_link_pelo_comando_link_recusa · H=ok · B=falha · prova (asserção)
test_link_pelo_python_recusa · H=ok · B=falha · prova (asserção)
test_copia_e_link_fora_dos_objetos_seguem_livres · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=15; prova (asserção)=3
```
O controle passa na base por desenho (guarda contra regressão do que segue livre). Os 38 subtestes da base não foram contados um a um; as 3 funções que os contêm caem na base.

## Mutantes
`bin/forge-mutante tests/mutantes/v048-ln-objetos-git-escrita.json` (rev=80a81f6f2482):
```
M1 · morreu · hooks/conformidade.py:2180
M2 · morreu · hooks/conformidade.py:133
M3 · morreu · hooks/conformidade.py:138
M4 · morreu · hooks/conformidade.py:2747
```
`bin/forge-mutante --cobertura --base e0e251db…`: `coberta · hooks/conformidade.py:2747 · v0451-n1n3.json:L1..L3, v048-…:M4`. Nenhuma condição mudada sem mutante; o alinhamento do `de` de L1 a L3 está correto (cobertura os resolve).

## Sondas fora da lista (conformidade, papel tech-lead)
Recusadas (rc 2): `cp -sl`, `cp -al`, `ln -T/--force/--symbolic/-r`, `ln` do diretório `objects`/`objects/ab`, `--git-path`, `$GIT_DIR`, `--show-toplevel/.git`, objeto como destino, `cp --link/--symbolic-link`, `os.symlink`, `os.link(src=…)`, `linkSync` (node), `link()` (perl), `File.link` (ruby), `d=…; os.link(d+…)`, `link $d/…`, `cd .git && ln`.
Livres (rc 0), esperado: `cp -a`, `cp -r`, `cp --reflink=always` (cópia, sem link), `cp`, `ln -s …/HEAD`.
Livre e indevido: `cd "$(git rev-parse --git-dir)" && ln objects/ab/<obj> h` (A1).
