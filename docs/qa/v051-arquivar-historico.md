---
tipo: qa
contrato: 1
pedido: v051
branch: melhoria/v051-arquivar-historico
commit: 837237bd302135ff4dce64718a4816feabc102f1
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-11
---
# QA: v051 (E2.8, PR 1405, E2.2 arquivar-historico)

Passada única, classe C, no head 837237bd. Reprovado por um defeito provado: guarda do repositório vermelha no CI e local (A1). O comportamento do comando passou em tudo o que o brief pede.

## Achados
- A1 (bloqueante) bin/forge-check:9552 · `SaidaSanitizada.test_todo_valor_de_caminho_numa_fstring_passa_pelo_sanitizador` falha (CI parte 3/10 e local): `arq.stem`, `arq.name`, `destino.name` crus nas f-strings de 9552, 9566 e 9571; usar `caminho_impresso`. Bug em docs/qa/bugs/.

## CI
CI do head 837237bd302135ff4dce64718a4816feabc102f1 vermelho em `suíte (python 3.12, parte 3/10)` (run 48817690912); partes 1, 4, 5, 6, 9 e 10 verdes, 2, 7 e 8 pendentes na leitura; `bateria (pareceres)`, `bateria (passos)`, `bateria (python 3.14)`, instalação e verificações longas verdes. Sem a linha `ci: ... verde`: o head não está verde.

## Ponta a ponta numa cópia do v049 real
Cópia em pasta temporária (nunca o /root/.forge-contrib/docs/pedidos/v049.md, cujo sha256 conferi igual depois), com pasta pessoal e `--raiz` próprios, `bin/` do head com o `bin/forge_erros.py` do PR 1404 por cima, para o `forge_erros` ler os dois. O v049 real tem 4731 linhas e 1194966 bytes, acima do TETO.
- Antes: `forge_erros.erros_dos_pedidos` na cópia: 0 erros, motivo `pedido v049.md: ilegível (link, pasta ou acima de 1000000 bytes)`.
- `forge-check arquivar-historico v049 --ate '2026-12-08 23:59'`: rc=0, `arquivado: 1387 linhas em docs/pedidos/arquivo/v049-historico-1.md (514395 bytes); pedido com 680907 bytes`.
- Linhas somadas iguais: pedido sem a linha `Arquivo:` (3345) + corpo do arquivo (1387) = 4732 = as do original; multiconjunto de linhas igual; as duas partes na ordem do original; tudo fora do `## Histórico` idêntico.
- Protegidas (`LINHA_PROTEGIDA` do hook): 2427 antes, 2427 no pedido, 0 no arquivo.
- Tamanhos: pedido 680907 e arquivo 514395, os dois abaixo de 1000000. TETO em bin/forge_erros.py:20 segue 1_000_000; o PR 1405 não toca esse arquivo.
- Depois: `forge_erros` lê os dois: 25 erros, 0 motivos, as 25 chaves com o prefixo `v049@` (chave do pedido de origem).
- Borda: `--ate '2026-12-11 23:59'` numa 2ª cópia gerou 725172 bytes (abaixo do teto) e 470130 no pedido; repetir o `--ate '2026-12-08 23:59'` depois dele dá rc=1 `nenhuma linha ... nada movido`.
- Ordem da gravação, por leitura do código: o destino é aberto sem seguir link (`abrir_o_arquivo`), escrito, `fsync`, e só então o pedido é reescrito (`seek`/`write`/`truncate`), sob `flock`; acima do teto recusa antes de qualquer escrita.

## Vermelho antes do verde
`bin/forge-testes --vermelho da7ae52b786e8a5d4cee80c0c7123aacee4e4a73 --modulos test_arquivar_historico`:
```
vermelho: base=da7ae52b786e head=837237bd3021 módulos=test_arquivar_historico (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge-testes, changelog.d/v051-arquivar-historico.md
contagem: prova (API ausente)=13; prova (asserção)=1
```
Local, só os afetados: `python3 -m unittest test_arquivar_historico` em tests/: 14 testes, OK.

## Mutantes (tests/mutantes/v051-2.json e v051-3.json, M4 a M19)
`bin/forge-mutante` recusou por carga (`o semáforo da máquina saiu 3 ... load1/nproc 1.00 no teto 0.75`; "Nada foi executado"). Apliquei à mão, um por cópia, o `de` → `para` exato (cada `de` aparece uma vez) e rodei `test_arquivar_historico` (controle verde: 14 OK): os 16 (M4 a M19) morreram. Lista contra o diff: as guardas novas (`--ate`, link, hook, protegida, comparação da marca, vazio, teto, abrir destino, n livre, sem Histórico, fim da seção, ordem) têm mutante; sem guarda sem mutante.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Linhas somadas iguais, nada some nem muda | test_nenhuma_linha_some_nem_muda; ponta a ponta no v049 | multiconjunto e ordem | passou |
| Linha protegida não sai do pedido | test_protegidas_pelo_hook_seguem_no_pedido; ponta a ponta (2427) | selo, entrega, parecer, DECISÃO DO DONO | passou |
| Arquivo gravado antes de o pedido perder linhas | leitura do código (`fsync` antes do `truncate`); test_pasta_do_arquivo_que_e_link_recusa | falha ao abrir o destino não muda o pedido | passou |
| TETO de 1000000 não sobe; acima dele nada se move | test_arquivo_acima_do_teto_da_leitura_recusa_e_nada_muda; bin/forge_erros.py:20 | arquivo acima do teto | passou |
| `forge_erros` lê os dois | test_erros_lidos_sao_os_mesmos_com_a_chave_do_pedido; ponta a ponta com o forge_erros do PR 1404 | chave do pedido de origem | passou |
| `--ate`, pedido por caminho ou link, sem Histórico, sem linha, 2ª vez | testes de recusa e test_segunda_vez_abre_o_arquivo_seguinte | forma da hora, link, vazio, n livre | passou |
| Guarda de saída sanitizada do repositório | test_forge.SaidaSanitizada (afetado pelo diff de bin/forge-check) | valor de caminho em f-string | falhou (A1) |
