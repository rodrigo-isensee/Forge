---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-apaga-retomada
commit: d0b67f3668cebb213474f014e7005eedf0cd1208
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-21
---
# Review de segurança: v049 E1.3234, PR 1647 (COPIA-APAGA-AO-ENVIAR, corte P5b: M10 e M14 item 2), revalidação

Segunda rodada, por delta. A primeira (reprovada no `c7fe2348`) fica no git. Delta lido com `forge-check parecer delta`: `c7fe2348..d0b67f36`. No domínio estão `hooks/agentes.py` e `tests/test_agentes_copia_some.py`. Fora dele, mas conferidas por guardarem a correção, as duas specs em `tests/mutantes/`.

Gatilhos: hook de controle do Forge (o `agentes` recusa o disparo e a retomada), git rodado pelo hook fora do sandbox numa pasta que o brief nomeia.

## Achados anteriores
- A1 (bloqueante), corrigido. A retomada confere agora a cópia nas duas formas do brief: `recusar_retomada_sem_copia` passa `COPIA_DO_BRIEF` (`hooks/agentes.py:1063`) a `recusa_da_copia` e a `copia_sumida` (`:1012`, `:1028`). O disparo segue com `COPIA_JA_CRIADA` (`:1636`, valor padrão), então a cópia "(novo)" que o autor ainda vai criar não é recusada. Testes: `Retomada.test_brief_novo_com_a_copia_apagada_recusa` (a antiga sonda S1), `Retomada.test_brief_novo_com_a_copia_presente_libera` e `Disparo.test_brief_novo_sem_a_copia_libera`. Em `tests/mutantes/v049-copia-apaga-retomada-3.json`, o mutante que volta a forma da retomada para "(já criada)" morre no primeiro desses testes.

## Delta conferido
- A S1 rodou de novo contra o head `d0b67f36`. A retomada de um brief "(novo)" com a cópia apagada deu rc=2, com `R-BRIEF` e `brief gerar --volta`; na rodada anterior, rc=0. O disparo "(novo)" sem a cópia deu rc=0, como deve, e a retomada "(já criada)" com a cópia apagada continuou em rc=2.
- Sondas novas, também na forma "(novo)". Retomada com a cópia em outra branch: rc=2. Retomada com a pasta recriada fora de cópia (o A10, o Write recriando a pasta): rc=2. As duas passam pela mesma `copia_sumida` que já estava conferida para "(já criada)".
- `textos_do_autor` (`:1048`): o brief que o `ler_brief` recusa (None) agora fica de fora, sem o TypeError que soltava a conferência dos outros briefs do mesmo autor. Isso fecha uma liberação por erro. Teste: `Retomada.test_brief_recusado_pelo_leitor_nao_solta_os_demais`. O mutante que tira o `dados is not None` está na mesma spec, e o do sha256 foi ajustado em `tests/mutantes/v049-copia-apaga-retomada.json`.
- `COPIA_DO_BRIEF` (`:973`) só casa a linha "cópia só sua" seguida de um caminho absoluto entre crases. O brief de parecer continua fora por `ETAPAS_DE_PARECER`. Recusar um "(novo)" cujo autor nunca criou a cópia é o lado seguro (volta pelo brief novo).

**Suíte:** CI do head `d0b67f36`: as dez partes da suíte, a instalação, a catraca, a bateria (pareceres, passos, verificações longas, python 3.14) e a mutação das três specs do diff estão verdes. Só `bateria (espera parecer)` está pendente, à espera deste parecer. Localmente, `tests.test_agentes_copia_some` deu 27 testes OK.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: o delta, a sonda S1 de novo, duas sondas novas (que herdam `Cenario` do teste, num diretório temporário, sem rede) e `gh pr checks 1647`. Continuam faltando no ambiente gitleaks, semgrep, osv-scanner, zizmor e actionlint. É uma lacuna, mas o delta não traz segredo, workflow nem dependência.
