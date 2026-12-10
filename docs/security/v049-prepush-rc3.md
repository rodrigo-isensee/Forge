---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-prepush-rc3
commit: 8dc90a5b739d5fe7c774170ed61c973d116389ff
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (E1.517, PR 1218)

Rodada 1 no head 8dc90a5b. Revisados: o trecho do dono em `.githooks/pre-push` (:676-681), a classe `EsperaDoRotulo` em `tests/test_pre_push_afetados.py` (:476-515), a spec `tests/mutantes/v049-prepush-rc3.json` (M1 a M4) e o fragmento `changelog.d/v049-prepush-rc3.md`.

- ci: 8dc90a5b739d5fe7c774170ed61c973d116389ff verde
CI do PR 1218 no 8dc90a5b: CI (run 47533368143), Obsoletas e Catraca concluídos com sucesso. A catraca está em espera só pelo rótulo do dono (R-CONFORMIDADE: mudança em `.githooks/pre-push`, arquivo protegido), sem outra violação.

## Gatilhos
Gatilhos: controle do Forge mudado (hook do git `.githooks/pre-push`, arquivo travado), R-VERIFY, R-CONFORMIDADE.

## Conferência
- Afrouxa: não. Antes, rc 3 do plano dirigido caía em `causa=testes` e saía 1. Agora sai 3. Os dois são diferentes de zero, e o git aborta o envio em qualquer saída diferente de zero. O envio continua barrado, e só a mensagem e o código mudam.
- Falha fechada preservada. A saída 3 vem antes de `anotar` (:715-719), então a espera não grava `.dirigida` nem `.verde`. O T1 confere isso (`*.dirigida` vazio). O `trap` já foi desfeito (:670), como no ramo do rc 1, e a trava (fd 9) se solta na saída do processo, como antes.
- Escopo da condição (:678). `completa=0` só ocorre em `afetados()` com plano dirigido. O envio curto (`curta=1`) mantém `completa=1` (:580) e não entra no ramo. `nada=1` roda `true` (rc 0), o que confirma a equivalência declarada no M4. Fora do dirigido, rc 3 continua falha (T3). Os demais códigos diferentes de zero (rc 1, timeout, sinal) continuam com causa e saem 1 (T2).
- Origem do rc 3: só `desfecho` do `bin/forge-testes` (:785-793), com testes verdes e catraca 3, ou catraca 1 com só violações liberáveis por rótulo (R-CUSTO e NAO_LIBERAVEL ficam vermelhos). Um teste vermelho dá 1. Se um rc 3 espúrio surgisse, o envio continuaria barrado.
- Nada some sem aviso. O ramo `causa=`/"falharam"/`exit 1` fica intacto (:683-689). A spec `v0451-suite-morta.json` continua casando com o texto dele. Os testes que exigem "testes do Forge falharam" em outros arquivos usam rc diferente de 3 ou o plano completo. Nenhum chamador do hook em `bin/`, `scripts/` ou `hooks/` compara a saída do pre-push com 1.
- Mutantes: M1 a M3 apontam para T1 a T3, e M4 é equivalente com o motivo certo. Não foram rodados nesta máquina, conforme o brief.
- Para o PR 2 do desenho (fora deste escopo): quando a PQ de pré-envio do `forge-check` aceitar `rc=3`, ela deve exigir rc 3 junto com a linha `pre-push: espera`, e nunca contar isso como verde nem como prova de árvore.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas usadas: leitura do diff 181afe19..8dc90a5b, shellcheck no hook (rc 0) e os testes afetados `tests.test_pre_push_afetados` no head (39 OK). O delta não mexe em segredo, workflow nem dependência. Não houve varredura de segredos porque o diff não toca configuração nem credencial.
