---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-atalho-promocao-ajustes
commit: 77d5a30e9e2e644f16d5464091ea13a873174b53
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-26
---
# QA: v049 (ajustes da promoção no atalho, PR 1823)

Aprovado. No brinquedo, com o atalho e a `forge-copia` do head, a passada do laço é cortada aos 60 s e a trava de limpeza fica livre. O registro diz data, teto, duração e código, mas não o que a passada cortada já tinha promovido (A1).

- ci: 77d5a30e9e2e644f16d5464091ea13a873174b53 verde

Lido em `gh pr checks 1823`: todos os jobs não pulados passaram; pendente só `bateria (espera parecer)`.

O A1 do QA no PR 1820 está fechado: numa cópia do head sem a chamada `promover_esperas 60` do laço, `test_o_laco_promove_com_a_sessao_ainda_aberta` cai com "o modelo não existia quando a sessão saiu: só o fechar promoveu"; no head, passa.

## Achados

- A1 (recomendado) scripts/jarvis:228 · Passada cortada perde a saída: a 1.ª espera é promovida e o promover-<projeto>.log fica só com `rc=124`, sem a linha `promovida` (stdout em buffer). Reproduzido; com `python3 -I -u` a linha fica.
- A2 (recomendado) scripts/jarvis:229 · O fechar que mata a passada do laço em curso não deixa linha `passada`: no brinquedo, o modelo foi criado e o registro ficou vazio. Reproduzido com o fechar sem sobra de teto.

## Critério → teste → resultado
Os dois achados são baixos: a promoção e a trava não são afetadas. A saída perdida no corte já ocorria na base, e por isso o A1 não bloqueia.

Sem especificação com `CA-n`: os critérios são as promessas do PR.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| P1 laço com teto de 60 s | CT-01; `test_toda_promocao_tem_teto` | promoção de 200 s | passou |
| P2 corte não prende a limpeza | CT-01 | `flock` em `limpeza.trava` depois do corte | passou |
| P3 registro das 20 últimas passadas | CT-02; `test_registro_guarda_data_e_duracao_das_20_ultimas_passadas` | 26 passadas | passou |
| P4 registro guarda a saída da última passada | CT-01, CT-03 | passada inteira e cortada | passou na inteira; falhou na cortada (A1) |
| P5 fechar usa o que sobra do teto | CT-03, CT-04 | teto de 1, 2 e 3 s | passou |
| P6 o código da sessão não muda | CT-01 a CT-05 | rc 7 | passou |
| P7 laço provado com a `forge-copia` de verdade | cópia sem a chamada do laço | laço separado do fechar | passou |

## Cenários e resultado real
Brinquedo: subclasses da `DePontaAPonta` do head, fora do repositório, com `claude` e `sleep` falsos. O corte foi provocado por uma pausa posta na cópia temporária da `forge-copia`.

| CT | Cenário | Resultado |
|---|---|---|
| CT-01 | passada do laço demora depois de promover a 1.ª espera | cortada em 60 s (`teto=60 segundos=60 rc=124`); modelo criado; trava livre; sem a linha `promovida` |
| CT-02 | 26 sonos do laço, espera incompleta | 20 linhas, todas `passada`; a última é a do fechar (`teto=299`) |
| CT-03 | `FORGE_LIMPEZA_TETO` 1 e 2 | teto 1: a limpeza é cortada, a tela avisa, a espera fica e nada entra em `promover-proj.log`; teto 2: promove (`teto=2 rc=0`) |
| CT-04 | teto 3, depois de já promovido | sem espera, nenhuma passada nova |
| CT-05 | fechar com o laço no meio da passada | rc 7 em 6,9 s, trava livre, registro vazio (A2) |
| CT-06 | corte entre os dois `rename` da promoção | `rc=124`; a passada seguinte não roda, porque a espera já saiu; modelo sem âncora, caso que o desenho já registra (seção 3) |

No brinquedo, o `--enviadas` sai com 2 por não haver `gh` nem credencial.

## Vermelho antes do verde
`python3 -m unittest tests.test_jarvis_promove_dependencias` no head: 16 testes, OK.

`bin/forge-testes --vermelho 6e37dfceb95703944fc74aacca864e1398768298 --modulos test_jarvis_promove_dependencias`:

```
vermelho: base=6e37dfceb957 head=77d5a30e9e2e módulos=test_jarvis_promove_dependencias (restrito por --modulos)
revertidos à base: README.md, changelog.d/v049-atalho-promocao-ajustes.md, scripts/jarvis
mantidos no HEAD: tests/mutantes/v049-atalho-promove-dependencias-2.json, tests/mutantes/v049-atalho-promove-dependencias.json, tests/test_jarvis_promove_dependencias.py
contagem: não prova (passa na base)=12; prova (asserção)=4
```

Provam: o teto de 60 s, o registro das 20 passadas, o corte no fechar e a trava ocupada.

## Mutantes
Evidência do CI (dois jobs `mutação (specs do diff)` no head), sem rodada local:

```
base=fdbe6ab3d9871bf83f3e498c3e7ba7e771e1e1bf mb=fdbe6ab3d9871bf83f3e498c3e7ba7e771e1e1bf rev=4e1655e227db434431674b3b170e48c9158e4f7c
```

As 16 guardas de `tests/mutantes/v049-atalho-promove-dependencias.json` e `-2.json` morreram.

`bin/forge-mutante --cobertura --base 6e37dfceb95703944fc74aacca864e1398768298`: as linhas 225, 227, 229 e 239 de `scripts/jarvis` saem `coberta`. A 226 (recorte do histórico) não tem mutante declarado; à mão, `tail -n 20` e a troca do `grep '^passada '` por `cat` fazem o módulo cair.

## Carga
`cpu.stat` do cgroup: início `usage_usec 51807384478`; fim `usage_usec 53460092978`, `throttled_usec 20407427363`. As durações acima não são medida de velocidade.

## Não verificado
- Se 60 s bastam para conferir dependências do tamanho real (cerca de 490 MB), e a promoção fora do sandbox num projeto real.
- Reflink: o `cp` é falso, como nos testes vizinhos.
