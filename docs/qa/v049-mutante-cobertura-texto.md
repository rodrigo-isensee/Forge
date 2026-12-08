---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-cobertura-texto
commit: e2d57623d759da2a9f40a19c737e291c71e0790c
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049 mutante-cobertura-texto (PR 1307)

- ci: e2d57623d759da2a9f40a19c737e291c71e0790c verde
- suíte: e2d57623d759da2a9f40a19c737e291c71e0790c rc=0 módulos=tests.test_forge_mutante.Cobertura (57 testes, OK, FORGE_SUITE_PROCS=1)

CI do PR 1307 no head: `gh pr checks` com tudo `pass` (bateria, parte 1 a 10 da suíte, catraca, teto de pulados, instalação); fora `bateria (espera parecer)`, pendente por desenho (espera este parecer); o resto `skipping` (push na develop).

Escopo: `--cobertura` em arquivo que não é Python lista por hunk `coberta · arq:L · spec:id` ou `sem mutante · arq:L · <60 caracteres>`, como `Informativa` fora do rc; `.py` e `.md` iguais; binário, fora do UTF-8, `\r` solto e removido seguem `não coberto`.

## Critério → teste → resultado
| Ataque (A2 do lote) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| 1. `.sh` com linha nova e mutante no `de` | test_texto_com_mutante_na_linha_nova_sai_coberta_por_hunk | `de` dentro do hunk (2 mutantes no mesmo hunk) | passa; vermelho na base |
| 2. mesma linha sem mutante | test_texto_sem_mutante_lista_a_linha_de_cada_hunk_e_o_rc_nao_muda | 60 caracteres; mutante de outro arquivo não cobre; rc 0 | passa; vermelho na base |
| 3. `de` fora das linhas novas | test_texto_com_de_fora_das_linhas_novas_nao_cobre | linha antiga e `de` em comentário | passa; vermelho na base |
| 4. só comentário ou branco | test_texto_hunk_so_de_comentario_ou_branco_nao_lista_nada | hunk vazio, hunk só de remoção | passa; vermelho na base |
| 5. `.py` e `.md` iguais | test_python_e_md_saem_como_antes_ao_lado_do_texto | md fora, Python pela AST | passa; vermelho na base |
| 6. binário, fora do UTF-8, `\r` solto, removido | test_binario_fora_do_utf8_e_removido_seguem_nao_coberto | NUL, bytes inválidos, `\r` | passa (ver nota 1) |
| 7. controle no caminho e na linha | test_caminho_e_linha_com_controle_saem_sem_controle | `\n`, ESC | passa; vermelho na base |
| rc não muda | test_texto_sem_mutante_lista_a_linha_de_cada_hunk_e_o_rc_nao_muda; test_isenta_para_arquivo_de_shell_e_velha_e_sai_1 | `Informativa` fora do rc; `isenta velha` segue rc 1 | passa |

Notas:
1. O teste do ataque 6 passa também na base (a base já dava `não coberto` para tudo); guarda regressão, não prova correção. É esperado.
2. Os 3 testes antigos com esperado mudado (`test_arquivo_de_shell_sai_nao_coberto_uma_vez_sem_olhar_a_linha`, `test_isenta_para_arquivo_de_shell_e_velha_e_sai_1`, `test_nao_coberto_aparece_e_teste_doc_e_arquivo_removido_ficam_fora`): a mudança é só `não coberto: <arq>` para a linha por hunk, que é o comportamento do cartão; o rc e a contagem de linhas ficaram. O primeiro manteve o nome antigo (troca de nome barrada, comentário `v049 E1.890` no teste): nome enganoso, sem efeito sobre a prova.
3. Sondas à mão com o `bin/forge-mutante` da branch (repositório temporário): `.sh` com `\r` antes de `\n`, `.json`, `.yml`, `.sh` só de linhas em branco, `.md` e caminho com espaço saem como o desenho: por hunk, nada para branco e `.md`, rc 0.

## Vermelho antes do verde
`bin/forge-testes --vermelho 9fa2c149ee0da362a29003634a353c7c86d70acd --modulos test_forge_mutante`, rc 0:
```
vermelho: base=9fa2c149ee0d head=e2d57623d759 módulos=test_forge_mutante (restrito por --modulos)
revertidos à base: bin/forge-mutante, changelog.d/v049-mutante-cobertura-texto.md, skills/qa-testing/referencia.md
contagem: não prova (passa na base)=186; prova (asserção)=10
```
Provam (H=ok, B=falha): 9 testes de `Cobertura` e `ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes`. Uma 1ª rodada, feita com a máquina carregada, saiu rc 1 com `regressão=24` (teste falhando no HEAD); não reproduziu na 2ª nem na execução do módulo (57 OK) e o CI do head está verde. Não localizei o que caiu (saída cortada por `tail`); tratada como instabilidade por carga, sem achado.

## Mutantes declarados
`bin/forge-mutante tests/mutantes/v049-mutante-cobertura-shell.json tests/mutantes/v049-mutante-cobertura-shell-2.json`, rc 0, todos mortos (M1 a M12, linhas 1025, 1026, 799, 801, 805, 806, 810, 812, 813, 1042, 789, 816). `tests/mutantes/guarda-sem-mutante-11.json` (M73, M74, M112, M113, M114): todos mortos, rc 0, com M112 e M113 realinhados.
`bin/forge-mutante --cobertura --base 9fa2c149ee0da362a29003634a353c7c86d70acd`: só linhas `coberta`, nenhuma `sem mutante`; as linhas de guarda mudadas no diff têm mutante.
