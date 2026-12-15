---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-medida-tamanho
commit: cc6bd2dce618d7869207d73824cebec972dbdec8
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049, PR 1502 (COPIA-LEVE-DISCO, medida da cópia), E1.2307

- ci: cc6bd2dce618d7869207d73824cebec972dbdec8 verde
`gh pr checks 1502` no head 2c2afa61 (cc6bd2dc mais o parecer de review, só docs/reviews): suíte 1/10 a 10/10, mutação das duas specs, instalação 3.14, catraca (conferência), bateria (passos, pareceres, verificações longas, 3.14) em pass; só `bateria (espera parecer)` pendente.

## Achados
- A1 (recomendado) tests/test_forge_disco_tamanho.py:98 · Sonda minha: trocar `except FileNotFoundError` do stat da entrada (bin/forge_disco.py:51) por `except OSError` passa os 13 testes; erro de permissão viraria subcontagem silenciosa. Falta teste do ramo de falha do stat (M5 troca por IsADirectoryError).

## Critério → teste → resultado
O brief fala em 11 testes; o arquivo tem 13 (3 de Meta, 1 por ataque 1, 2, 4, 6, 4 de Erros, 2 de Corrida).

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Ataque 1: atalho (pasta enorme, pai, arquivo) não é seguido | Atalhos.test_atalho_para_pasta_enorme_e_para_o_pai | laço e fora da cópia | passou; M6 morreu |
| Ataque 2: hardlink conta uma vez | Hardlinks.test_hardlink_conta_uma_vez | mesmo inode, 2 caminhos | passou; M7 morreu |
| Ataque 3: erro com caminho, nunca 0 | Erros (4 testes) | ausente, arquivo no lugar da pasta, permissão, raiz sumida | passou; M2, M3, M4 morreram |
| Ataque 4: alternates ficam fora | Alternates.test_objetos_emprestados | clone --shared x --no-local | passou |
| Ataque 5: apagado na varredura fica fora | Corrida (2 testes) | arquivo e pasta | passou; M1, M5 morreram |
| Ataque 6: igual ao du, nomes estranhos | IgualAoDu.test_nomes_estranhos | espaço, acento, quebra de linha, tab (±1 bloco) | passou; M8 morreu |
| D0: folga 10 MB, sem teto fixo | Meta (3 testes) | limite exato e +1 byte, árvore > 50 MB | passou; M9 a M12 morreram |

## Cenários e resultado real
- Testes do item: `python3 -m unittest tests.test_forge_disco_tamanho`: `Ran 13 tests ... OK`.
- Vermelho antes do verde (`bin/forge-testes --vermelho 36263f3373316c7a5746304e72041105dc244adc --modulos tests.test_forge_disco_tamanho`): `vermelho: base=36263f337331 head=2c2afa61894e`; revertido à base `bin/forge_disco.py`; 13 de 13 `H=ok · B=erro · prova (API ausente)`; `contagem: prova (API ausente)=13`. A base prova só por API ausente; o vermelho por comportamento vem dos mutantes.
- Mutantes M1 a M12 lidos no CI (`gh run view --job`, jobs das duas specs, base=64ae2cb5): todos `morreu` (M1 e M5 por erro do teste com o controle verde). Minha rodada local do `forge-mutante` não rodou: máquina acima do teto (load1/nproc 1.00 no teto 0.75), nada executado; vale o CI. Conferido contra o diff: as guardas de forge_disco.py:40, 44, 45, 50, 51, 54, 58, 66 têm mutante; a do stat da entrada (:51) só com a troca fraca de M5 (A1).
- Medida de uma cópia de exemplo (a cópia desta rodada, sem alternates): `tamanho_da_copia` = 97189888 bytes; `du -sk` = 94912 KiB = 97189888 bytes; igual.
- Sem chamador ainda (escopo): não há fluxo, permissão nem acessibilidade além da função.
