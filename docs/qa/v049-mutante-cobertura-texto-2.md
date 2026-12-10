---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-cobertura-texto-2
commit: 7055ead725208088c6e54921d1cf18fc2d3527e8
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049 mutante-cobertura-texto-2 (PR 1311, volta do cartão A2)

- ci: 7055ead725208088c6e54921d1cf18fc2d3527e8 verde
- suíte: 7055ead725208088c6e54921d1cf18fc2d3527e8 rc=0 módulos=tests.test_forge_mutante.Cobertura (60 testes, OK, FORGE_SUITE_PROCS=1)

CI do PR no head: `gh pr checks` com tudo `pass` (bateria em partes, suíte 1 a 10, catraca, conferência, teto de pulados, instalação); só `bateria (espera parecer)` pendente, por desenho (espera este parecer); o resto `skipping` (push na develop). Delta testado: o diff de `643e5a76` (develop com o PR 1307) ao head, 7 arquivos.

## Critério → teste → resultado
| Achado do PR 1307 | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 segurança: faixa por mutante recalculada por hunk (10 mil hunks e 16 mutantes, ~20 s) | test_texto_com_muitos_hunks_e_mutantes_sai_em_tempo | 10 mil hunks, 16 mutantes, teto 3 s | passa; vermelho na base |
| A3: `de` repetido no arquivo cobria | test_texto_com_de_repetido_nao_cobre | `de` duas vezes, rc 0, sem `coberta` | passa; vermelho na base |
| A2: U+2028/U+2029 no caminho saíam crus | test_separador_de_linha_e_de_paragrafo_saem_como_controle | caminho e linha com U+2028/9 | passa; vermelho na base |
| A1 review: rc da linha Python igual ao da base; classe `Informativa` fora | test_condicao_nova_sem_mutante_sai_1_e_com_mutante_declarado_sai_0 e test_nao_coberto_aparece_e_teste_doc_e_arquivo_removido_ficam_fora | `sem mutante` (Python) rc 1; `texto sem mutante` rc 0 | passa |
| Rótulo próprio `texto sem mutante` | test_texto_sem_mutante_lista_a_linha_de_cada_hunk_e_o_rc_nao_muda; test_isenta_para_arquivo_de_shell_e_velha_e_sai_1 | texto vs Python no mesmo diff | passa; vermelho na base |

## Vermelho antes do verde
`bin/forge-testes --vermelho 643e5a76944138e13a7d91f622a318ed8a02e8e9 --modulos test_forge_mutante`, rc 0:
```
vermelho: base=643e5a769441 head=7055ead72520 módulos=test_forge_mutante (restrito por --modulos)
revertidos à base: bin/forge-mutante, changelog.d/v049-mutante-cobertura-texto-2.md, changelog.d/v049-mutante-cobertura-texto.md, skills/qa-testing/referencia.md
contagem: não prova (passa na base)=176; prova (asserção)=23
```
Entre os 23, os 3 testes novos do delta (`muitos_hunks`, `de_repetido`, `separador_de_linha`) e os de `Cobertura` com o rótulo novo.

## Mutantes declarados
- `bin/forge-mutante --cobertura --base 643e5a76944138e13a7d91f622a318ed8a02e8e9`, rc 0: só linhas `coberta` (786 M11/M13, 803 M9/M7, 812 M8, 813 M14, 816 M10/M12, 1041 M15) e `isenta · bin/forge-mutante:810(base)`. Toda linha de guarda mudada tem mutante; a isenta cruza (não é `isenta velha`) e o motivo se sustenta: a condição `m["arquivo"] == arquivo` saiu do laço dos hunks para o cálculo da faixa e a linha nova a mantém, coberta por M7 (que a troca por `True`) e por M9.
- Rodada oficial `bin/forge-mutante` das duas specs `--base 643e5a76`: **rc 2, sem veredito**, duas tentativas: "o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75" (load 6,2 em 4 núcleos; `forge-pesado status` livre). Nada foi executado; não vale como prova.
- Suprimento à mão (não substitui a rodada): cada um dos 15 mutantes de `bin/forge-mutante` (M1 a M15) aplicado numa cópia limpa, com o `de` único conferido, e o teste declarado rodado: 15 de 15 falharam sob o mutante (`morreu`); o controle verde está na linha `suíte` acima. Não distingue falha de asserção de erro de carga, por isso a rodada oficial fica como pendência do autor ou do `tech-lead`, quando a carga baixar.

## Sondas à mão (repositório temporário, `bin/forge-mutante` da branch)
`.sh` com mutante de `de` em lista (duas trocas), `de` com `\n` final e `de` único: saem `coberta` sem erro, rc 0. O delta não abre furo novo: `texto sem mutante` fica fora das faltas da catraca (`FALTAS_DE_MUTANTE` só lê Python, com o prefixo `sem mutante`) e do rc.

## Veredito
Os quatro achados do PR 1307 (A1, A2 e A3 da segurança; A1 do review) fecharam, com teste que cai na base; a isenta se sustenta; o delta não abre furo. Sem achado bloqueante. Pendência registrada: a rodada oficial dos mutantes, bloqueada por carga da máquina.
