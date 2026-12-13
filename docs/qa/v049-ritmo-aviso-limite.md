---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-ritmo-aviso-limite
commit: b65d73de95be5d3ea6f9021f83b175c73ac969ff
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-12
---
# QA: v049 (E1.1698, PR 1424, E1.1696 SUG-AVISO-LIMITE-DA-CONTA, parte 1)

- ci: b65d73de95be5d3ea6f9021f83b175c73ac969ff verde

O run 49050222805 (headSha b65d73de, success) teve todos os jobs verdes (suíte 10/10, passos, python 3.14, verificações longas, instalação, teto de pulados, catraca (conferência), árvore já provada); só `bateria (espera parecer)` espera este parecer. Depois de b65d73de só há o commit de parecer 54a41661 (review), docs apenas; o run dele também terminou success.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Uso a 79% sem aviso; duplicata de streaming conta uma vez; mensagem fora de 5 h fica fora | `AvisoLimiteConta.test_79_por_cento_sem_aviso` | logo abaixo do limiar (79/80) | passou; vermelho na base |
| Uso a 80% com uma linha de aviso | `test_80_por_cento_com_aviso_de_uma_linha` | limiar inclusive | passou; vermelho na base |
| `limite_conta` ausente: não medido | `test_limite_ausente_nao_medido` | vazio | passou; vermelho na base |
| `limite_conta` inválido (texto, 0, negativo, bool, fração, null): não medido, rc 0 | `test_limite_invalido_nao_medido_e_rc_0` | 0, negativo, tipo | passou; vermelho na base |
| Uso sem leitura (sem pasta, fora da janela, arquivo velho, symlink): não medido, nunca 0% | `test_uso_sem_leitura_nao_medido` | janela de 5 h, symlink | passou; vermelho na base |
| Modo que grava o ritmo não muda | `test_modo_que_grava_o_ritmo_fica_igual` | regressão | passou; guarda de regressão, passa na base por desenho |

## Cenários e resultado real
- Testes do módulo na cópia do head: `python3 -m unittest -q tests.test_ritmo` · 36 testes, OK.
- Vermelho antes do verde: `bin/forge-testes --vermelho 71c98e2893f7293f69baea209d63d5980125f71e --modulos test_ritmo` · rc=0, `vermelho: base=71c98e2893f7 head=54a4166157d9 módulos=test_ritmo`; `contagem: não prova (passa na base)=31; prova (asserção)=5` (os 5 são os de `AvisoLimiteConta` que cobrem 79/80%, limite ausente, inválido e uso sem leitura; os 31 restantes já existiam ou são a guarda de regressão).
- Mutação: `bin/forge-mutante` recusou pela carga (`saiu 3 ... load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado`, rc=2). Rodei à mão os 15 mutantes das duas specs (`v049-ritmo-aviso-limite.json` M1 a M8 e `-2.json` M9 a M15), um por vez, cada um numa cópia sem `.git`, só com os testes declarados: M1 a M15 `morreu rc=1`, nenhum sobreviveu; controle sem mutante: `AvisoLimiteConta` OK. Cada `de` aparece uma vez em `bin/forge-ritmo`.
- Cobertura declarada: `bin/forge-mutante --cobertura --base 71c98e28...` lista as linhas 141, 151, 159, 162, 163, 164, 167, 173, 175, 178 e 181 de `bin/forge-ritmo`, todas com mutante declarado. As 2 specs fora da lista do brief do autor são aceitas.
- Janela de carga: sem `cpu.pressure` no cgroup; `cpu.stat` ao fim da rodada: `usage_usec 67796408729`, `nr_throttled 126901`, `throttled_usec 7380380563` (contadores acumulados do cgroup; no início da rodada li só `usage_usec 67733008556`). A carga alta barrou o `forge-mutante`; o veredito dos testes é por asserção e não depende de tempo.
- Acessibilidade e E2E de navegador: não se aplicam (CLI, sem interface).
