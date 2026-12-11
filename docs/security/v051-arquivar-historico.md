---
tipo: revisao-seguranca
contrato: 1
pedido: v051
branch: melhoria/v051-arquivar-historico
commit: 837237bd302135ff4dce64718a4816feabc102f1
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-11
---
# Review de segurança: v051 (E2.9, PR 1405, `forge-check arquivar-historico`)

Passada única no head 837237bd (o ce9eba79 acima dele só traz o parecer de QA). Reprovado: o CI do head está vermelho (A3, o mesmo defeito do A1 do QA). As propriedades de segurança pedidas valem no código e nas sondas; ficam duas recomendações (A1 não explorável, A2 a corrigir antes do merge).

Gatilhos: controle protegido (bin/forge-check), registro do pedido (linhas protegidas pelo hook conformidade), escrita em arquivo.

CI do head 837237bd302135ff4dce64718a4816feabc102f1: vermelho em `suíte (python 3.12, parte 3/10)` (run 48817690912); sem linha de CI verde neste parecer.

## Achados
- A1 (recomendado) bin/forge-check:9544 · não explorável: a linha DECISÃO DO DONO fica; só sai a linha de data vazia que o `LINHA_PROTEGIDA` do hook casa junto com ela em várias linhas (0 casos em 17585 casamentos reais). Manter no pedido toda linha coberta pelo trecho do `finditer` no texto inteiro.
- A2 (recomendado) bin/forge-check:9563 · nenhum teste prende a ordem arquivo-antes-do-pedido: os mutantes à mão MO (pedido reescrito antes do arquivo) e MF (sem fsync) sobrevivem. Teste com os.fsync que levanta OSError: pedido igual byte a byte.
- A3 (bloqueante) bin/forge-check:9552 · CI do head vermelho: SaidaSanitizada falha (caminho cru em f-string em 9552, 9566, 9571; mesmo defeito do A1 do QA). Não explorável como ataque (o id passa por ID_DE_PEDIDO), mas o portão exige o CI verde.

## Sondas
- S1 · `python3 -m unittest tests.test_forge.SaidaSanitizada` no 837237bd · espera: OK · obtido: FAILED (failures=1), interpolação crua de caminho em docs/pedidos/{PASTA_DO_ARQUIVO}/{destino.name}

## Detalhe dos achados
Ataques do brief, um por um (sondas em pasta temporária, `cmd_arquivar_historico` do head, protegidas medidas pelo `linhas_protegidas` do próprio hook):
- Apagar ou esconder linha protegida pelo `--ate` ou por linha forjada: a seleção (bin/forge-check:9543-9544) só leva linha com marca `- AAAA-MM-DD[ HH:MM]` da seção, e nunca a que o `LINHA_PROTEGIDA` do hook casa (uma fonte só, `linha_protegida_do_hook`; hook ilegível recusa). Selo, entrega conferida, parecer conferido e DECISÃO DO DONO na mesma linha: 0 perdidas (sonda S3 local). Linha forjada com data antiga só leva a si mesma. O que sai e alimenta portão sem ser protegido (`conferida`, `base do delta fixada pelo dono`, `patch do dono`, `DECISÃO TÉCNICA`) falha fechado: some a base (delta maior), a isenção ou a justificativa.
- A1: o regex do hook, aplicado ao texto inteiro, casa `- 2026-01-01 09:00:` + quebra + `DECISÃO DO DONO: ...` como um item só; o comando confere linha a linha e move a linha de data. Sonda: `{'- 2026-01-01 09:00:\nDECISÃO DO DONO: forjada sem bullet': 1}` perdido no multiconjunto do hook, o texto da decisão fica. Nos pedidos reais (/root/.forge-contrib e o Forge), os 122 casamentos de várias linhas só têm linhas em branco antes. Severidade baixa · esforço P · dono tech-lead.
- Ligação simbólica ou caminho fora: pedido por caminho (`../x`, `/etc/passwd`) e pedido que é link recusam; `docs/pedidos/arquivo/` que é link recusa sem mudar o pedido; link plantado em `<id>-historico-1.md` é pulado (`lexists`) e o arquivo vai para o `-2`. Abertura sem seguir link (`abrir_o_arquivo`, O_NOFOLLOW e S_ISREG).
- Corrida com outro escritor: `flock` exclusivo no pedido (9537), o mesmo do `gravar_no_historico` (11725); leitura, arquivo e reescrita sob a trava. O Edit à mão não trava, como antes deste PR.
- Arquivo parcial em falha: o arquivo é escrito, `flush` e `fsync` (9560-9563) antes de o pedido ser reescrito (9564-9569); falha antes disso deixa o pedido intacto e, no pior caso, linha em dobro no arquivo (o `forge_erros` deduplica pela chave). Falta o teste (A2): severidade baixa · esforço P · dono tech-lead. A reescrita do pedido no lugar, sem `fsync`, segue o padrão do `anotar` (a trava exige o mesmo inode).
- Teto: acima de 1000000 bytes no arquivo, nada se move (sonda: 1123329 bytes, rc 2, pedido igual); `TETO` de bin/forge_erros.py:20 segue 1_000_000 e o PR não toca o arquivo (decisão do dono de 2026-12-11 12:30).
- Limpar rastro de erro que a retro lê: as linhas vão inteiras, sob `## Histórico`, e a chave do `forge_erros` é a do pedido de origem com o hash da linha. Isso só vale com o PR 1404 (E2.1) na develop: hoje o `forge_erros` da develop não lê `docs/pedidos/arquivo/` (o teste do PR simula a leitura). Condição de merge, como manda a etapa E2.2: o 1404 entra antes do 1405.

Mutantes: o `forge-mutante` recusou por carga (load1/nproc 1.00 no teto 0.75, nada executado); apliquei à mão, numa cópia, M5, M7, M10, M11, M12 e M14 de tests/mutantes/v051-2.json e v051-3.json, e todos morreram; MO e MF (à mão, A2) sobrevivem. Módulo novo: `tests.test_arquivar_historico`, 14 testes OK.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática, sondas locais e mutantes à mão; sem varredura de segredos nem de dependências (o diff não traz dependência nem credencial).
