---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-leitura-neutra
commit: 6d795d3cc6da339184f77b4e20e50d736807dc29
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, leitura da cópia com pasta comum neutra (PR 2026, E900.1284)

Aprovado, sem achado no delta `111dd90d..6d795d3c`.

afrouxamento real: não. Contra o head aprovado, o `worktree add` passa a zerar os filtros (mais forte), o `worktree list` segue como antes e as três chaves novas (`core.attributesfile`, `core.sparsecheckout`, `core.sparsecheckoutcone`) são dado, com resposta igual à do git cru; os programas apontados pelo arquivo de atributos não rodam.

- ci: 6d795d3cc6da339184f77b4e20e50d736807dc29 verde

Lido por `gh pr checks 2026` no head: suíte (10 partes), instalação, verificações longas, catraca e mutação das cinco specs do diff passam; `bateria`, `bateria (pareceres)` e `pareceres` esperam este parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Cópia esparsa suja, limpa e com recorte: igual ao git cru | `test_copia_esparsa_acusa_o_arquivo_mudado_fora_do_recorte`, `test_modo_cone_da_copia_segue_valendo`, sonda | recorte por pasta, por padrão (arquivo, negado, glob), índice esparso, arquivo fora do recorte | passou |
| O arquivo de atributos da cópia volta a valer (fim de linha) | `test_arquivo_de_atributos_da_copia_vale_e_nao_roda_programa`, sonda | LF e CRLF, config local e `config.worktree`, caminho absoluto e com `~` | passou |
| A dica do reftable aparece quando deve | `RecusasNovas`, sonda | reftable, sha256, `files`, worktree ligada | passou; o A2 do parecer anterior está corrigido |
| Cópia comum, worktree e clone, limpos e sujos: nada mudou | `CopiaComum`, sonda | sem recorte | passou |

## Comparações feitas
`git()` do head lido antes do git cru (que regrava o índice), `HOME` falso, repositório novo a cada caso, git 2.53.0.

- Esparsa: 1358 comparações, 0 diferenças, em cópia comum, worktree ligada, clone e clone `--sparse`; sem recorte e com seis recortes; limpo, mudado fora e dentro do recorte, novo, apagado e preparado; `status`, `diff`, `ls-files -t`, `sparse-checkout list` e `worktree list`.
- Atributos: 288 comparações de `status` e `diff`, 0 diferenças.
- Reftable: o `status` sai 128 com `Corrigir:`, também na worktree ligada; com ela, o `git refs migrate` falha como a dica avisa; removida, migra e o `status` sai 0. No `files` não há mensagem. `worktree list` no reftable responde igual ao git cru.
- Nota, sem achado: pelo `git()`, o `worktree add` cria a pasta presa à pasta neutra, que some (comentário em `bin/forge-check`, `GIT_LISTAGEM`); não vi chamador em `bin/` nem em `hooks/`.
- O achado do submódulo do parecer anterior foi para as ideias e não é recontado aqui.

## Testes e mutação
- `python3 -m unittest tests.test_leitura_neutra` no head: `Ran 31 tests in 17.194s`, `OK`.
- `bin/forge-mutante --cobertura --base 111dd90d8e8e8bbec81abe02da313e11a5b93728`: a única condição Python mudada (`bin/forge-check:705`) tem mutante; as chaves novas da expressão têm um mutante cada em `tests/mutantes/v052-leitura-neutra-3.json`. Mutação: vale o CI do sha, não rodei à mão.

Vermelho antes do verde (como root), saída de `bin/forge-testes --vermelho 111dd90d8e8e8bbec81abe02da313e11a5b93728 --modulos test_leitura_neutra`:

```
vermelho: base=111dd90d8e8e head=6d795d3cc6da módulos=test_leitura_neutra (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge_git.py, docs/qa/v052-leitura-neutra.md, docs/reviews/v052-leitura-neutra.md, docs/security/v052-leitura-neutra.md
CopiaComum.test_arquivo_de_atributos_da_copia_vale_e_nao_roda_programa · H=ok · B=falha · prova (asserção)
CopiaComum.test_copia_esparsa_acusa_o_arquivo_mudado_fora_do_recorte · H=ok · B=falha · prova (asserção)
CopiaComum.test_modo_cone_da_copia_segue_valendo · H=ok · B=falha · prova (asserção)
CopiaComum.test_worktree_add_nao_roda_o_filtro_da_copia · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=27; prova (asserção)=4
```
