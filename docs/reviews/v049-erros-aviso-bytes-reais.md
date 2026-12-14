---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-erros-aviso-bytes-reais
commit: 858b1d66c5a40361806813eb9c69e0f0cda7c62e
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049

## Achados
- A1 (bloqueante) bin/forge_erros.py:77 · o aviso mede por um 2.º stat pelo caminho, depois de o ler() fechar o descritor: segue link (o ler() recusa), mede outro momento e, sem o arquivo, sobe FileNotFoundError sem tratamento (a base nunca levantava). Medir os bytes lidos no mesmo descritor (len dos dados do ler()), com teste da corrida.

## Sondas
- S1 · ler() envolto que apaga docs/pedidos/v049.md depois de ler, então erros_dos_pedidos(raiz) · espera: retorno sem exceção, como na base baadf75e · obtido: FileNotFoundError [Errno 2] sem tratamento
- S2 · ler() envolto que troca o pedido de 10 bytes por link para arquivo de 950000 bytes depois de ler · espera: sem aviso (o lido tem 10 bytes) · obtido: aviso "perto do teto (950000 de 1000000 bytes)"
- S3 · ler() envolto que regrava o pedido de 10 bytes com 1500000 bytes depois de ler · espera: sem aviso (o lido tem 10 bytes) · obtido: aviso "(1500000 de 1000000 bytes)", acima do teto de um texto que foi lido

## Parecer
Reprovado (E1.2077, PR 1470, 1.ª rodada). O diff (base baadf75e) troca, em `bin/forge_erros.py:77`, a medida do aviso de tamanho de `len(texto.encode())` para `arq.stat().st_size`, soma o teste `AvisoDeTamanho.test_bytes_invalidos_avisam_o_tamanho_real_do_arquivo`, a spec `tests/mutantes/v049-erros-aviso-bytes-reais.json` e alinha o de/para da spec `tests/mutantes/v049-erros-aviso-tamanho.json`. O sintoma do cartão (o U+FFFD triplicava os bytes inválidos) some, mas a medida nova não fala do mesmo arquivo nem do mesmo momento do limite de leitura.

A1 · `bin/forge_erros.py:77` · o `ler()` (linhas 45-56) abre uma vez com `O_NOFOLLOW`, confere `S_ISREG` pelo `fstat` do descritor, lê até `TETO + 1` bytes e fecha. O `arq.stat()` da linha 77 é outra chamada, pelo caminho, depois do fechamento: segue link (S2), mede o arquivo como está depois da leitura (S3: o aviso diz 1.500.000 de 1.000.000 de um texto que passou no teto) e, se o arquivo some na janela, levanta `FileNotFoundError` que nenhum chamador trata (S1; `janela`, `linha_do_pr_main` e `ao_anotar` chamam `erros_dos_pedidos`). Gatilho real: o arquivamento do Histórico (`forge-check`, que move linhas do pedido para `docs/pedidos/arquivo/`) ou um checkout em outra sessão enquanto o registro de erros é lido. As mesmas sondas na base baadf75e não dão exceção nem aviso. O próprio critério de reversão do PR ("se o aviso passar a divergir do arquivo lido") descreve S3. Sugestão: medir os bytes que o `ler()` leu, no mesmo descritor (por exemplo, o `ler()` devolver também `len(dados)`, ou um irmão que devolva os bytes e o chamador decodifique), e um teste de comportamento com o arquivo trocado ou apagado depois da leitura. Severidade: bloqueia (defeito provado com gatilho, `R-REVIEW`).

Arquivo vazio e ausente, sem corrida: vazio lê `""`, não é `None`, e `st_size` 0 não avisa (executado: sem aviso nem motivo); ausente na abertura cai no `None` do `ler()` e vira motivo "ilegível", como antes. O defeito é só a janela entre a leitura e o `stat`.

O resto confere: 1 linha de código, dentro do H1; a guarda mudada tem mutante declarado na spec nova, e o aplicado à mão (volta a `len(texto.encode())`) faz o teste novo falhar; o de/para alinhado da spec antiga, aplicado (`>` para `>=` com `st_size`), faz `test_limiar_de_90_por_cento_e_exclusivo` falhar. Na correção do A1, o de/para das duas specs muda de novo com a linha 77. Fragmento `changelog.d/v049-erros-aviso-bytes-reais.md` presente; `R-NEUTRO` sem achado; `AntiDuplicacao` OK.

- ci: 858b1d66c5a40361806813eb9c69e0f0cda7c62e verde
checks do run 49234016806 concluídos e verdes no commit, fora `bateria (espera parecer)`, que espera o parecer.
- suíte: rc=0 módulos=tests.test_forge_erros
