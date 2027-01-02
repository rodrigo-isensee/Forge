---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-rotulo-pelo-jarvis
commit: 7c62dbbbaf4fcd462d2e376a7b443f30bfba7bf0
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-02
---
# QA: v052 (E900.1850), PR 2106

## Parecer
Aprovado. Os três modelos trazem a linha, o projeto novo a recebe, a ferramenta aceita o parecer preenchido e os dois testes do item falham sem a entrega. Um achado recomendado.

O head revisado está um commit depois do `Revisar-sha` do brief; a diferença é a cópia de `docs/security/_modelo.md`.

afrouxamento real: não. A regra ganha uma condição para pôr o rótulo e não perde nenhuma; os cortes na `R-COPIA` são de explicação; os testes só ganham casos; hooks, ferramentas e `tests/config.json` não mudam.

- ci: 7c62dbbbaf4fcd462d2e376a7b443f30bfba7bf0 verde

## Achados
- A1 (recomendado) bin/forge-check:5207 · o esqueleto de `forge-check parecer novo` (review, qa, segurança) não traz a linha `afrouxamento real:` que os modelos e a `R-CONTRIB` agora pedem; quem parte dele a omite e o rótulo fica retido. Incluir a linha no esqueleto.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: os três modelos trazem a linha, uma vez, fora dos blocos lidos por máquina | CT-01 `test_linha_uma_vez_e_fora_dos_blocos_lidos_por_maquina` | zero ou duas linhas; dentro de `## Achados` ou `## Sondas` | passou |
| CA-2: a regra diz que sem a linha, ou com `sim` sem decisão do dono, o rótulo não é posto | CT-02 `test_sem_a_linha_do_afrouxamento_o_rotulo_nao_e_posto` | linha ausente; `sim` | passou |
| CA-3: projeto novo recebe os três modelos com a linha | CT-03 sonda com `forge-init` em pasta vazia | `n/a` | passou |
| CA-4: a ferramenta aceita o parecer com a linha; registrar o que ocorre sem ela | CT-04 sonda com `forge-check docs` | linha ausente; marcador sem preencher; veredito inválido | passou |

## Cenários e resultado real
- CT-01 e CT-02, só os dois testes do item: verdes no head e vermelhos na base.
- CT-03: 39 arquivos criados; a linha está em `docs/reviews/_modelo.md:36`, `docs/qa/_modelo.md:29` e `docs/security/_modelo.md:35`.
- CT-04: ver as sondas. Sem a linha, a ferramenta não recusa; a consequência é só a da regra (o rótulo não é posto), como o corpo do PR declara.
- Acessibilidade, permissões e E2E: `n/a`, a entrega é texto e teste.

Saída do vermelho (`forge-testes --vermelho 5b1c87f5708f5a6fe8e0b1ea6711afa294481c67`, restrito aos dois testes):

```
vermelho: base=5b1c87f5708f head=7c62dbbbaf4f módulos=test_jarvis_rotulo_pelo_dono,test_modelos_parecer_avisos_2 (restrito por --modulos e pelo filtro -k)
test_sem_a_linha_do_afrouxamento_o_rotulo_nao_e_posto · H=ok · B=falha · prova (asserção)
test_linha_uma_vez_e_fora_dos_blocos_lidos_por_maquina · H=ok · B=falha · prova (asserção)
contagem: prova (asserção)=2
```

Mutação, pelo registro do CI (run 53252954234, job `mutação (specs do diff)`): "sem spec de mutação no diff: nada a provar". O diff não muda linha de guarda em código. Nenhuma mutação nem suíte rodou nesta máquina.

## Sondas
- S1 · três modelos do projeto novo preenchidos, linha com `não` e motivo · espera: aceito por `forge-check docs` · obtido: rc=0
- S2 · os mesmos sem a linha · espera: registrar o comportamento · obtido: rc=0, sem aviso
- S3 · os mesmos com a linha do modelo sem preencher · espera: registrar o comportamento · obtido: rc=0, sem aviso
- S4 · controle: parecer de QA com veredito inválido · espera: recusa · obtido: rc=1
- S5 · `forge-check parecer novo` para review, qa e segurança · espera: esqueleto com a linha · obtido: rc=0, sem a linha nos três
