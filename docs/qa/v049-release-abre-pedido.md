---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-release-abre-pedido
commit: eded2e002d543db1c820171673ce5c0da837aa34
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-09
---
# QA: v049 (E1.1154, PR 1357, volta 1, delta c0f40899..eded2e00)

Base 9d7aca27. Revalidação só do delta (`forge-check parecer delta`: script, 12 testes, specs -2 e -3, changelog). Cópia própria por `forge-copia clone ... --revisao`; um teste por vez, `FORGE_SUITE_PROCS=1`. Parecer anterior (8963b03d, reprovado por A1) substituído por este.

- ci: eded2e002d543db1c820171673ce5c0da837aa34 verde

Leitura do CI (`gh pr checks 1357` no head: as 10 partes da suíte, bateria (passos, python 3.14, verificações longas, pareceres, suíte verde falta parecer), instalação, teto de pulados, catraca e catraca (conferência) em pass; só `bateria (espera parecer)` pendente)

## Achados
- A4 (recomendado) scripts/abrir-pedido-release.py:5 · na virada de minor o `Depende de:` herdado é o da versão anterior; o uso não diz que --depende-de é obrigatório ali (o review e a segurança aceitaram deixar para cartão).

## Fechamento dos achados da volta
| Achado | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 dígitos não ASCII | test_ataque_3_versao_fora_da_forma_sai_2_sem_gravar; test_origem_so_de_nome_ascii_sem_zeros_a_esquerda | `٠`, `０`, `𝟎` na versão e no nome da origem | fechado |
| A2 origem ilegível = traceback rc 1 | test_origem_ilegivel_sai_2_sem_gravar; test_erro_de_leitura_ou_gravacao_sai_2 | UTF-8 inválido, OSError na leitura e no os.open | fechado |
| A3 zeros à esquerda e tamanho | test_origem_so_de_nome_ascii_sem_zeros_a_esquerda | `0.049.5`, `00.49.05`, 7 dígitos | fechado |
| origem só arquivo comum | test_origem_que_nao_e_arquivo_comum_fica_de_fora | pasta, simbólico, FIFO | fechado |

## Provas
Os 12 testes de tests/test_abrir_pedido_release.py, um por vez: 12 OK.

Vermelho do delta (`bin/forge-testes --vermelho c0f40899 --modulos test_abrir_pedido_release`, saída 0):
```
vermelho: base=c0f408991c7f head=eded2e002d54 módulos=test_abrir_pedido_release (restrito por --modulos)
... ataque_3 · H=ok · B=falha · prova (asserção)
... erro_de_leitura_ou_gravacao · H=ok · B=erro · prova (exceção)
... origem_ilegivel · H=ok · B=falha · prova (asserção)
... origem_que_nao_e_arquivo_comum · H=ok · B=erro · prova (exceção)
... origem_so_de_nome_ascii_sem_zeros_a_esquerda · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=7; prova (asserção)=3; prova (exceção)=2
```
Os 7 que passam na base são os testes de comportamento já aprovados no c0f40899; os 5 do delta caem na base e passam no head.

Mutantes (`bin/forge-mutante` nas três specs, rev eded2e002d54; a 1ª tentativa recusou por carga e repetiu depois): RAP-M1 a M20 todos `morreu`, rc 0 (M14, M17 e M18 por erro do teste declarado, com o controle verde). `--cobertura --base c0f40899`: a linha 74 coberta por M11, M14 e M15; nenhuma guarda do diff sem mutante.

Sondas de antes, repetidas no head (`python3 -I`, pasta com `release-0.49.4.md`): `٠.٤٩.٥`, `１.２.３`, `𝟎.49.5`, `0.049.5`, `00.49.05`, 40 noves e 7 dígitos: rc 2, nada gravado; `0.49.999999` e `0.49.5` rc 0. Origem: pasta `release-0.50.0.md` e FIFO ficam de fora (rc 0, a origem cai para a 0.49.4, sem travar); bytes `ff fe` rc 2 com a mensagem "origem ... ilegível", sem traceback; nome de origem com `٠` ignorado. O caso do simbólico pendente fica no teste (o hook do sandbox barra a criação dele na minha linha de comando, então não sondei à mão). Não resta traceback com rc 1; nenhuma regra afrouxada (só se estreita a entrada aceita).

## Parecer
Aprovado no head eded2e00: A1, A2 e A3 fecharam; resta A4 (recomendado, cartão depois do merge).
