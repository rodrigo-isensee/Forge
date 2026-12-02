---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-semaforo-pre-push
commit: fd3ebc14caaf258c6856ec35e11e0d4c7683bb9d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 (E14.1349, revalidação da volta 1 da proposta em patch do semáforo no envio local)

- ci: sem PR (proposta em patch; o CI roda no PR depois que o dono aplicar)

Delta lido (`forge-check parecer delta`, 973c61e4..fd3ebc14): só `docs/propostas/v048-semaforo-pre-push.patch` no domínio (`sem_pid` e o `parar` que o encerra, a guarda da pasta da máquina gravável, o semáforo em segundo plano com o teto `FORGE_SEMAFORO_ESPERA_S`, os mutantes M6 a M8 e os três testes novos). O patch foi aplicado com `git apply` numa extração da develop (Base-sha 268766ea) em pasta temporária fora do repositório; nenhuma cópia do repositório recebeu o arquivo travado.

## Gatilhos
Gatilhos: controle do Forge (`.githooks/pre-push`, hook `pesado`, R-TETO, R-VERIFY).

## Achados
- A3 (recomendado) docs/propostas/v048-semaforo-pre-push.patch:37 · FORGE_SEMAFORO_ESPERA_S não inteiro ('x y') aborta o semaforo_pesado na conta, depois de lançar o semáforo: ele fica órfão, sem teto nem wait, vivo após o hook (S5); a conta também avalia o valor ('a[$(cmd)]' executa). Validar só dígitos (senão 300) antes de lançar.

## Sondas

## Detalhe dos achados
Achados da rodada anterior:
- A1 (teto e parar): **resolvido.** O semáforo roda em segundo plano e a espera é um laço de `sleep 0.2`, então o trap age em até 0,2 s. S2: TERM no hook durante o semáforo que dorme dá `rc 1` em 0,0 s, semáforo morto, teste não rodou, "nenhuma prova foi anotada" e nenhum `.verde`/`.dirigida` gravado. S1: teto vencido (`FORGE_SEMAFORO_ESPERA_S=1`) com teste vermelho dá "passou do teto", o teste roda e `rc 1` com "testes do Forge falharam": o teto não pula checagem. Valores `abc`, `-5` e `0` encerram o semáforo na hora e a suíte roda e reprova o vermelho (S3).
- A2 (sandbox): **resolvido sem reabrir a escrita negada.** O patch não toca `.claude/settings.json`; pula quando `[ -w "$maq" ]` é falso. Conferido no sandbox real: `~/.forge/maquina` existe, o `mkdir -p` sai 0 e o `-w` é falso, logo o semáforo não roda (o teste `test_pasta_da_maquina_nao_gravavel_pula_sem_erro` cobre o caso pelo pai que é arquivo).

A3. Evidência: `.githooks/pre-push:655` depois do patch (`teto=$((SECONDS + teto))`), que vem depois do `&` e do `sem_pid=$!`. Sonda S5 (semáforo que dorme 120 s, teste verde): com `x y` e `1 1`, "syntax error in expression", o bash descarta o comando de topo (a linha que chama `semaforo_pesado`), segue para a suíte, o hook sai `rc 0` em 1,4 s e o `kill -0` no pid do semáforo ainda acha o processo depois; o `subprocess.run` que espera o hook fica preso até o tempo limite pelo pipe herdado. Com teste vermelho o envio reprova (S3): nenhuma checagem pulada, e a fila (fd 9) já vem fechada no filho. O valor `a[$(touch PWNED)]` criou o arquivo (S3). Caminho: sem atacante; a variável vem do ambiente de quem roda o `git push`, que já executa código ali, então não há fronteira nova; o efeito é o teto do A1 não valer com valor errado e um processo órfão segurando a saída do envio. Severidade baixa. Correção mínima: antes de lançar, `case "$teto" in ''|*[!0-9]*) teto=300 ;; esac`, com um teste de valor não inteiro e semáforo que dorme. Esforço P. Dono: o dono do `.githooks/pre-push` (arquivo travado, quem aplica o patch).

Observação aos testes do patch: `vivo()` lê `/proc/<pid>/stat`; num ambiente cujo `/proc` não mostra o pid (como este sandbox), ele levanta `FileNotFoundError` com o processo vivo. Os dois testes passam porque o processo já morreu; vale `ProcessLookupError` como único sinal de morto.

Rodado aqui: `python3 -m unittest tests.test_pre_push_semaforo -v` (9 OK) e `forge-mutante tests/mutantes/v048-semaforo-pre-push.json` (M1 a M8 morreram; M7 e M8 por erro do teste declarado), na extração com o patch aplicado; sondas S1 a S5 com o hook real em repositórios descartáveis em pasta temporária. A suíte inteira fica para o CI do PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, o teste novo, o `forge-mutante` e sondas locais; o delta não traz credencial, dependência nem workflow.
