---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-arquivo-vira-parte
commit: dbceb67fadcc597b6b4f398f4d4bfd9c2df4ba16
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: v049 (PR 1675, o arquivo de etapas vira a parte)

Etapa E1.3439, sobre a entrega E1.3407. Base `develop` em d38eb9b40ff4ff308d44d34f63f5ef9c42084569; head revisado dbceb67fadcc597b6b4f398f4d4bfd9c2df4ba16 (2 commits, 5 arquivos).

## Achados
- A1 (recomendado) bin/forge-check:10034 · O `fsync` cobre o arquivo, não a pasta `arquivo/`, onde ficam a troca de nome e a criação do novo. Numa queda de energia, o POSIX não garante essas entradas, e o pedido já pode ter perdido as linhas. Só por leitura, não reproduzido. Cartão: `fsync` da pasta antes de regravar o pedido.

## Parecer
Aprovado. **Afrouxamento real: não.** Nenhuma regra, recusa, teste ou hook perde alcance. A recusa de link e FIFO continua na abertura, agora feita duas vezes. A falha de gravação, que encerrava o comando com erro interno, vira aviso em stderr com o pedido intacto; o arquivamento é manutenção do registro e não era portão.

**1. Ordem gravar, `fsync`, tirar do pedido.** Correta. O lote é escrito, passa por `flush` e `fsync`, e só depois o texto do pedido muda em memória; o disco recebe o pedido na saída de `pedido_travado`, por `os.replace`. A minha sonda registrou as chamadas nesta ordem: `fsync`, regravação do pedido. Toda falha `OSError` antes disso devolve zero sem tocar no pedido. O limite é o A1.

**2. Queda entre a troca de nome e a abertura do novo.** Nada se perde. Sonda com interrupção nesse ponto: sobra só `exemplo-etapas-1.md`, o pedido fica igual e nenhuma linha some. A rodada seguinte abre o `exemplo.md` com cabeçalho e `## Etapas` e arquiva a etapa. Nesse intervalo, o `<id>.md` não existe, e nenhum leitor exige que exista. Queda depois da gravação e antes da regravação do pedido repete linhas no arquivo, como o PR declara.

**3. Conta do teto com lote grande.** Certa para a virada: soma os bytes do arquivo, da quebra de linha, do título e do lote; 500.000 não vira, 500.001 vira.
- O arquivo novo não é medido: na sonda, um lote de quase 500.000 B deu um arquivo de 500.160 B, pelo cabeçalho. O desenho aceita o lote sozinho acima do limite, e o PR declara os dois casos. O "nenhum acima de 500.000" do `Como medir` vale fora deles.
- O teto que trava a promoção é o de leitura, de 1.000.000 B. O lote sai do `## Etapas` do pedido, que tinha 85.471 B em 21/12 pelo desenho: há folga.

**4. PRs B e C do desenho.** Ficaram fora. O diff não toca `ler_pedido_brief`, e a lista de `## Etapas arquivadas` segue na forma antiga. Só muda a frase de referência em seção nova, item do PR A, e ela não cita ID de etapa.

**Leitor de erros.** A chave de `erros_dos_pedidos` usa o nome do arquivo. Se um `<id>.md` com `## Histórico` virasse parte, a chave mudaria de `<id>` para `<id>-etapas-<n>` (visto na sonda). Não é achado: o escritor não cria essa seção ali. Hoje, v048, v0481, v049 e release-0.50.5 só têm `## Etapas`; os 29 pedidos `versao-*` arquivados inteiros têm `## Histórico`, mas o maior soma 55.002 B, longe da virada.

**Testes e mutantes.** Os sete ataques do desenho têm teste com o nome pedido, mais o da linha cortada. `forge-mutante --cobertura` dá as cinco condições mudadas como cobertas, e as duas specs do diff passaram na mutação do CI. `--conferir --todas` não aponta trecho perdido nas specs antigas do arquivamento. A sonda usou o harness de `tests/test_brief_tamanho.py`, sem rodar suíte nem mutação local.

**Tamanho e forma.** 41 linhas a mais e 7 a menos em `bin/forge-check`, um comportamento. Nomes e docstrings dizem o que o código faz; o fragmento do changelog existe.

- ci: dbceb67fadcc597b6b4f398f4d4bfd9c2df4ba16 verde
Lido em `gh pr checks 1675` (run 51342774509): suíte 3.12 partes 1 a 10, teto de pulados, instalação, verificações longas e mutação das duas specs em pass. Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`; a `catraca (conferência)` passou.
