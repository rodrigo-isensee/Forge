---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-catraca-titulo-pede-rotulo
commit: 30d0623958d09d0efdbaa472958adfad6802577e
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: v052 E900.1503 (PR 2055, título mudado depois do rótulo pede o rótulo de novo)

Aprovado, sem achado aberto. A primeira rodada reprovou o head dcb9080b2ace53a881d308666cae137250bbbe2a só pelo A1, que está fechado; a revalidação está no fim.

- ci: 30d0623958d09d0efdbaa472958adfad6802577e verde
- afrouxamento real: não. A condição nova só tira a liberação pelo rótulo do próprio PR, e o que mudou desde a primeira rodada é o texto da espera e o teste. O rótulo é pedido só porque `tests/catraca.py` é arquivo protegido.

Gatilhos: controle do Forge (`tests/catraca.py`).

## Primeira rodada (dcb9080b2), que segue valendo para a trava
A trava está correta e só aperta: nela não há nada a mudar. A reprovação veio de fora dela: o arquivo de teste novo reprovava um teste estrutural que já existia, e o CI daquele head estava vermelho.

A condição nova só tira a liberação pelo rótulo do próprio PR (`tests/catraca.py:3053`); nenhum caminho passa a liberar. Um caso muda de vermelho para espera: título mudado com a lista de execuções fora do ar, porque ela deixa de ser consultada. Os dois barram o merge.

1. **Evento:** a troca é lida do registro de eventos do PR no GitHub (`tests/catraca.py:1696`), que o autor não edita. Título trocado e devolvido também conta.
2. **Hora:** vale a do servidor. No mesmo segundo do rótulo, pede de novo.
3. **Conta:** qualquer uma conta, inclusive robô e conta apagada (sondada). O rótulo reposto por outra conta não vale.
4. **Paginação:** a segunda página é lida; acima de 3 páginas ou com resposta incompleta, recusa.
5. **Rodada antiga repetida:** com o título mudado depois do rótulo, ela também pede o rótulo de novo, porque os eventos são lidos na hora. O uso do título gravado no evento já existia, este PR não o altera e o passo "Rodada mais nova no mesmo head decide" (`.github/workflows/catraca.yml:94`) é quem impede que uma rodada antiga decida. Não cabe neste PR.
6. **Bloqueio sem saída:** não há. O dono tira e põe o rótulo, e ele volta a valer; se cair no mesmo segundo da troca, basta repetir um segundo depois (sondado). PR que não precisa do rótulo não muda.

Os quatro arquivos do diff foram lidos: nada fora do que a etapa pede, e nenhum teste nem asserção que já existia saiu.

## Sondas
- S1 · no head dcb9080b2: tests.test_ambiente_git.LeituraEstatica.test_nenhum_modulo_roda_git_sem_o_ponto_unico · espera: OK · obtido: FAILED (failures=1), linha 37, `self.env` não é montado com sem_manutencao
- S2 · no head 30d062395: o mesmo teste da S1, junto com o módulo tests.test_catraca_titulo_pede_rotulo · espera: OK · obtido: Ran 18 tests, OK

## Revalidação (30d062395)
Delta lido inteiro, de dcb9080b2ace53a881d308666cae137250bbbe2a até o head: `tests/catraca.py` e `tests/test_catraca_titulo_pede_rotulo.py`.

- **A1 fechado.** O módulo importa `sem_manutencao` (`tests/test_catraca_titulo_pede_rotulo.py:15`) e a chamada ao git usa `env=sem_manutencao(self.env)` (`:38`), a correção pedida. O teste estrutural que reprovava passa (S2), e a parte 6 de 10 da suíte, antes vermelha, está verde no CI do head.
- **Texto da espera.** Em `tests/catraca.py:3076` muda só a mensagem: ela agora manda acertar o título antes e pedir ao dono que tire e ponha o rótulo. A condição, o código de saída e a lista de violações são os mesmos. A ordem dita é a certa, porque acertar o título depois do rótulo o derrubaria de novo. O texto é fixo e não leva o título do PR.
- **Asserção do teste.** A que conferia "ponha de novo" passou a conferir a frase nova inteira (`tests/test_catraca_titulo_pede_rotulo.py:67`): ficou mais exigente.
- **Defeito novo:** nenhum encontrado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Na primeira rodada rodaram os 17 testes do módulo novo, o teste estrutural da S1 e 8 sondas com respostas falsas da API, sem tocar em PR de verdade. Na revalidação rodaram os 18 testes da S2; as 8 sondas não foram repetidas, porque a lógica que elas cobrem não mudou. Suíte inteira e mutação da spec: CI do head. Varredura de segredo e de dependência à parte: não se aplica, o diff não toca nenhuma das duas.
