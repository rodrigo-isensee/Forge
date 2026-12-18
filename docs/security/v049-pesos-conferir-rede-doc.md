---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-pesos-conferir-rede-doc
commit: 6065dfc3ee6ec42cccbe71d697a39256173f8a09
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-18
---
# Review de segurança: v049-pesos-conferir-rede-doc (E1.2850, PR 1592, primeira rodada)

Diff lido inteiro contra a develop (`573b5309..6065dfc3`): `scripts/pesos-do-ci.py` (a função `acusar` e a ordem das mensagens do `--conferir`), `tests/test_pesos_do_ci.py` (um teste), `tests/mutantes/v049-pesos-conferir-rede-doc.json` (uma spec), a linha da skill `ritmo-e-corte.md` e o fragmento do changelog.

Afrouxamento real: não. O `--conferir` continua devolvendo rc=1 com pesos velhos e com a API fora (`scripts/pesos-do-ci.py:278`, `:280-282`). A mudança só imprime os motivos de chave antes da leitura da API (`:270`). Nenhuma guarda sai e nenhum limiar muda.

Gatilhos: nenhum no diff. É classe C. O script lê o token de leitura do CI e chama a API externa (`:221-232`), mas essas linhas ficam fora do diff.

Conferido sem achado:
- Sem dado novo na saída. Os motivos impressos antes da API vêm de `pesos_velhos` (`:91-99`), que lê só as chaves do arquivo versionado e o plano local. São as mesmas linhas que a base já imprimia no fim, agora em outra ordem. As linhas `peso fora do tempo medido` continuam saindo só depois da leitura da API (`:275-277`).
- Sem token na saída. O tratador de erro imprime só o nome da classe da exceção (`:281`), e a mudança não mexe nele. A sonda local (`python3 -I` sobre o script do head) passou um token sentinela no ambiente, com dois casos: um leitor que falha com o sentinela na mensagem, e o leitor real apontado para um endereço inalcançável. Nos dois, rc=1, nenhuma ocorrência do sentinela no stderr, e a chave fantasma saiu antes da linha de erro da API.
- A linha da skill diz que o `--conferir` exige rede e o token. Isso só documenta. Não cria fluxo novo de credencial nem workflow que escreva (`R-MAIN`, `R-CUSTO`).
- O teste novo (`tests/test_pesos_do_ci.py:398`) prova a ordem com a API fora. O módulo passou localmente (34 testes), e a spec de mutante do diff passou no CI.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head do PR, `895d3171`: suíte (10 partes), bateria, catraca, instalação e mutação da spec do diff concluídas e verdes. Esse head é o `6065dfc3` mais só os pareceres de review e de QA. Ferramentas de segredos, dependências, SAST e workflow ausentes do PATH (lacuna). O diff não toca dependência, workflow nem segredo. Fiz uma busca local por formas de chave no diff, sem ocorrência.
