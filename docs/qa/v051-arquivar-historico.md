---
tipo: qa
contrato: 1
pedido: v051
branch: melhoria/v051-arquivar-historico
commit: eafbbf2c0ed44a0612d29bba0639ab398f8788ac
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-11
---
# QA: v051 (E2.8, PR 1405, E2.2 arquivar-historico), revalidação no head eafbbf2c

Reprovado por um defeito provado no CI: `suíte (python 3.12, parte 5/10)` vermelha (A2). O A1 anterior (SaidaSanitizada) está resolvido e o comando passa ponta a ponta numa cópia do v049; o que quebra é um teste do próprio PR sobre a develop que já tem o PR 1404.

## Achados
- A2 (bloqueante) tests/test_arquivar_historico.py:102 · `test_erros_lidos_sao_os_mesmos_com_a_chave_do_pedido` falha sobre a develop e6738ce2 (CI parte 5/10): com o `forge_erros` do 1404 a raiz já lê `arquivo/`, e somar `erros_dos_pedidos(outra)` conta o erro velho duas vezes (3 chaves, esperado 2). Usar só a raiz. Bug em docs/qa/bugs/.

## CI
Head eafbbf2c0ed44a0612d29bba0639ab398f8788ac: `suíte (python 3.12, parte 5/10)` e `bateria` vermelhas (run 48820990165, anotação do job 150109802525: `test_arquivar_historico ... test_erros_lidos_sao_os_mesmos_com_a_chave_do_pedido tests/test_arquivar_historico.py:102`); `bateria (passos)`, `bateria (pareceres)`, `bateria (python 3.14)`, instalação e verificações longas verdes; `catraca` espera o rótulo. Sem a linha `ci: ... verde`: o head não está verde. Reproduzi a falha numa cópia do head com `bin/forge_erros.py` de origin/develop por cima: `Ran 16 tests ... FAILED (failures=1)`, mesma chave duplicada; sem o forge_erros da develop, os 24 testes (`test_arquivar_historico` e `SaidaSanitizada`) passam, e por isso o local não viu.

## O que mudou (delta 837237bd..eafbbf2c) e A1 anterior
- A1 resolvido: `caminho_impresso` em `arq.stem`, `arq.name`, `destino.name`; `test_forge.SaidaSanitizada` e `test_arquivar_historico` OK. Bug `fstring-sem-sanitizador` fechado.
- Regra nova lida no diff: sai só a linha marcada até `--ate` que não é protegida (qualquer linha do trecho que o `LINHA_PROTEGIDA` casa, incluso o caso data vazia + `DECISÃO DO DONO`) e não cita etapa ainda em `## Etapas` (mesma tokenização `[\w.]+` do `etapas_do_proximo`, então `E1.1.` com ponto final não é lida lá nem aqui: consistente). Gravar ou `fsync` falho: rc 2, pedido intacto (`test_falha_ao_gravar...`). O pedido é regravado no mesmo inode, sob `flock`, depois do `fsync` do arquivo.

## Ponta a ponta numa cópia do v049 real (pasta temporária; o original ficou intacto, sha256 b175caee... igual antes e depois)
Cópia com `bin/` do head e `bin/forge_erros.py` da develop e6738ce2 (já com o 1404). O v049 tem 4736 linhas e 1196552 bytes, acima do TETO.
- Antes: `erros_dos_pedidos`: 0 erros, `pedido v049.md: ilegível (link, pasta ou acima de 1000000 bytes)`.
- `forge-check arquivar-historico v049 --ate '2026-12-09 23:59'`: `arquivado: 1414 linhas em docs/pedidos/arquivo/v049-historico-1.md (506976 bytes); pedido com 689912 bytes`.
- Linhas somadas iguais: o multiconjunto de linhas do original menos pedido menos arquivo é vazio (0 perdidas); as 7 linhas novas são só a referência `Arquivo:`, o cabeçalho do arquivo e brancos. Linhas marcadas: 4369 antes = 2955 no pedido + 1414 no arquivo.
- Protegidas (`LINHA_PROTEGIDA`): 2427 antes, 2427 no pedido, 0 no arquivo (multiconjunto igual). O estado das etapas (`etapas_do_proximo`, 186 linhas) é idêntico antes e depois.
- Tamanhos: pedido 689912 e arquivo 506976, os dois abaixo de 1000000; TETO em bin/forge_erros.py:20 segue 1_000_000 e o PR não o toca.
- Depois: `forge_erros` da develop lê os dois: 25 erros, 0 motivos, chaves com o prefixo `v049@`.
- Borda: `E1.1` citada numa linha antiga fica no pedido; `E1.1.` com ponto final sai (igual ao `proximo`).
- Ordem da gravação: o destino é aberto sem seguir link, escrito e sincronizado antes do `seek`/`truncate` do pedido.

## Vermelho antes do verde
`bin/forge-testes --vermelho 837237bd302135ff4dce64718a4816feabc102f1 --modulos test_arquivar_historico`: `base=837237bd3021 head=eafbbf2c0ed4`; contagem: prova (asserção)=4; prova (exceção)=1 (os testes de regra novos do delta caem na base). Contra a da7ae52b (parecer anterior): 13 provas por API ausente e 1 por asserção.

## Mutantes (v051-2, v051-3, v051-4: M4 a M23)
`bin/forge-mutante` recusou por carga (`o semáforo da máquina saiu 3 ... load1/nproc 1.00 no teto 0.75`; nada executado); `--cobertura --base da7ae52b` sem linha de guarda sem mutante. Apliquei à mão, um por vez, o `de` → `para` exato (cada `de` aparece uma vez) em cópia descartável e rodei os `testes` de cada um: os 20 (M4 a M23) morreram, incluso M20 a M23 do delta (etapa listada, trecho do hook, `OSError`, `fsync`).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Linhas somadas iguais | test_nenhuma_linha_some_nem_muda; ponta a ponta no v049 | multiconjunto e ordem | passou |
| Linha protegida e linha de etapa listada ficam | test_protegidas_pelo_hook_seguem_no_pedido; test_estado_das_etapas_listadas_nao_muda; ponta a ponta (2427) | data vazia + DECISÃO; `entregue`/`em curso` | passou |
| Arquivo gravado antes de o pedido perder linhas | test_falha_ao_gravar_o_arquivo_deixa_o_pedido_igual; test_pasta_do_arquivo_que_e_link_recusa | falha de fsync e destino link | passou |
| TETO de 1000000 não sobe; acima dele nada se move | test_arquivo_acima_do_teto_da_leitura_recusa_e_nada_muda; bin/forge_erros.py:20 | arquivo acima do teto | passou |
| `forge_erros` lê os dois | ponta a ponta com o forge_erros da develop; test_erros_lidos_sao_os_mesmos_com_a_chave_do_pedido | chave do pedido de origem | falhou sobre a develop (A2); o comportamento real passou |
| Guarda de saída sanitizada | test_forge.SaidaSanitizada | caminho em f-string | passou |
