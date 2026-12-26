---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-solta-run
commit: 676dc7ceaf4ffc8f91a21040f44ade49260b9919
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v049, cópia terminada só com os registros do Forge (PR 1824, E1.4016)

**Reprovado por um achado.** A lista fechada dos seis nomes está certa e resiste aos ataques de nome, pasta e troca. Falta a leitura negada: com uma pasta ilegível ao lado dos registros, a cópia que a base segurava passa a sair, e o trabalho dentro dela se perde em duas rodadas da limpeza.

- ci: 676dc7ceaf4ffc8f91a21040f44ade49260b9919 verde

Os checks do head estão verdes, com o job de mutação das specs do diff; pendentes só os que esperam o parecer.

## Gatilhos
Gatilhos: nenhum item da lista da R-SEGURANCA; parecer pedido pelo brief, por afrouxar a guarda COPIA-LIMPAR-PYCACHE de uma remoção fora do sandbox.

## Achados
- A1 (bloqueante) bin/forge-copia:1176 · Pasta ilegível ao lado dos seis registros: o status sai com rc 0 e só avisa no erro padrão, que o `ler` descarta. A base segurava pelos registros; agora a cópia vai ao .lixo e a rodada seguinte apaga o trabalho sem conferir. Reproduzido (S1 a S3).

## Sondas
- S1 · seis registros e `.forge/run/sub/trabalho.txt`, `sub` com modo 000; `varrer --seco` · espera: fica, como na base · obtido: sairia
- S2 · a mesma cópia; `varrer --apagar`, `sub` volta a 755, `varrer --apagar` · espera: a cópia e o trabalho.txt ficam, como na base · obtido: 1ª rodada a move ao .lixo e falha; a 2ª apaga o trabalho.txt
- S3 · o mesmo com a pasta 000 em `.forge/pareceres` e em `dados/` ignorada na raiz · espera: fica, como na base · obtido: o trabalho.txt some nas duas

## Detalhe dos achados
**A1: a leitura negada solta a cópia.** Severidade média; esforço P; dono: o autor do corte 1 (E1.3986).

- **Evidência:** `sujeira()` lê o status em `bin/forge-copia:1201` e só olha o código de saída e a saída padrão (`:1207`); `ler()` descarta a saída de erro (`:1123`). Para a pasta que não abre, o git escreve `could not open directory`, sai com 0 e não lista nada. `terminar_lixo` apaga a sobra sem conferir (`:1693`).
- **Caminho:** um processo com outro usuário (um contêiner, por exemplo) ou um agente com erro deixa numa pasta ignorada da cópia uma subpasta que o dono da limpeza não lê. O item acaba e a limpeza automática roda. A cópia vai para o `.lixo`, o apagar falha na pasta ilegível, e o trabalho fica fora do lugar. Quando a permissão volta, a rodada seguinte o apaga.
- **O que é novo:** o buraco da leitura já existe na base para a cópia **sem** registros (sondado: `sairia` nas duas versões). Com os registros, a base segurava. É essa trava, acidental, que o PR tira. O brief exige que a leitura negada siga segurando, e a decisão do dono só cobre a cópia em que "só restam" os registros.
- **Correção mínima:** na `sujeira()`, o status que escreve qualquer coisa na saída de erro segura a cópia, mesmo com código 0, sem procurar o texto do aviso, que muda com o idioma. Fecha também o caso da base. É proposta, não testei: o autor confere que o status de uma cópia legítima não escreve nada ali.
- **Teste e mutante:** as entradas S1 a S3, no `limpar` e no `varrer --apagar`, com a cópia e o arquivo no lugar no fim; um mutante que ignora a saída de erro. O superusuário lê a pasta 000: o teste precisa rodar sem esse privilégio ou simular o aviso.

## Ataques do corte 1 no código entregue
Rodados na base e no head, em repositórios temporários. IDs do modelo de ameaças da E1.3985.

| Ataque | Resultado no head |
|---|---|
| A1, só os seis registros | sai, como decidido (na base, ficava) |
| A6, nome desconhecido: dez formas (retorno de carro, quebra de linha, espaço antes e depois, maiúsculas, byte fora do UTF-8, `violacoes.jsonl`, `agentes.json`, `erros.log.1`, `pesado.fila/a`) | todas seguram |
| A8, pasta com cada um dos seis nomes e uma nota dentro; repositório aninhado sem commit | todos seguram |
| Pasta vazia com nome de registro | sai, sem conteúdo a perder |
| Registro posto no índice à força; arquivo versionado chamado `!! .forge/run/testes.log` | seguram |
| A4, nota ou pasta posta entre a conferência e o apagar, no `limpar` e no `varrer --apagar` | seguram: a releitura pega |
| A2, link no lugar de `.forge` ou de `.forge/run` | segura, pelo teste T6 do PR, que rodei verde; sem sonda minha |
| Leitura negada na pasta | **solta: achado A1** |
| Leitura negada só no arquivo de registro | sai; é um dos seis, perda decidida |

## Cabe na decisão do dono?
- **Os seis nomes:** sim. A decisão de 2026-12-26 12:53 aceita a perda deles, e o código solta só esses, ignorados e com o caminho exato. Entre eles está o `comandos.jsonl`, que guarda recusas dos hooks: some junto, dentro do decidido.
- **A pasta ilegível:** não. Ali não se sabe o que resta (A1).
- **Afrouxado além do texto da decisão:** a regra vale em todos os modos do `varrer`. O `--entregues` e o `--enviadas` soltam por estar tudo num ramo vivo do origin, não pelo fim do item, e o `--entregues` sai com PR aberto e sem a trava de uso recente. A perda é a mesma, dos seis registros, e o uso por processo vivo segue conferido (`em_uso`). Não bloqueia; o Jarvis confirma com o dono se "cópia terminada" inclui a entregue.
- Mudança, commit não enviado e stash seguem segurando (teste T5 do PR, verde). Pareceres não mudam neste corte.

## Riscos aceitos e ferramentas
- **Aceito pelo dono (2026-12-26 12:53):** o conteúdo dos seis registros se perde com a cópia, também se alguém escreveu trabalho num deles.
- **Condição de instalação, não deste merge:** o A12 do modelo de ameaças (guardar o `varrer --seco` da versão nova e conferir uma amostra no origin, com `FORGE_LIMPEZA=0` até lá).
- **Não sondado:** link no arquivo de registro e link trocado no meio da conferência. O hook recusou a chamada com a sonda de link, e não a refiz por outro meio. Pela leitura, a releitura usa a mesma `sujeira()` que o T6 prova, e o link no arquivo sai com o alvo intacto, como o A2 do modelo já declara.
- **Mutação:** pelo job do CI, verde no head; não a rodei aqui.
- **Ferramentas:** leitura do diff, os 7 testes novos (verdes) e sondas locais. Nenhuma varredura de dependência ou segredo: o diff não traz nenhum dos dois.
