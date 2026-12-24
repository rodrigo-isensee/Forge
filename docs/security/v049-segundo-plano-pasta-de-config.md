---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-segundo-plano-pasta-de-config
commit: e664faf48b81bdd8ce96b964a865f79c85fe53d0
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049-segundo-plano-pasta-de-config

Gatilhos: hook da fábrica (controle de processo, R-TETO)

afrouxamento real: sim. Motivo: numa condição do ambiente (A1), o hook deixa de recusar o que a base recusava, também sem a variável. Não é intencional e a correção é de uma condição.

## Achados
- A1 (bloqueante) hooks/segundo_plano.py:45 · o valor não absoluto, inclusive a variável ausente, é resolvido contra o diretório atual; se este não existe, a resolução falha e a recusa vira dúvida `interno`. Reproduzido; a base recusava. Contraria "sem a variável, nada muda" do changelog.

## Sondas
- S1 · evento com shell vivo na pasta de sempre, sem CLAUDE_CONFIG_DIR, diretório atual do processo inexistente · espera: saída 2 com R-TETO, como na base 8eb3ce531 · obtido: saída 0 e `segundo_plano: duvida interno FileNotFoundError`

## Detalhe dos achados
**A1**, severidade baixa, esforço P, dono: o autor do hook. O controle é de disciplina de processo, já libera na dúvida e deixa registro; não há dado nem credencial em jogo. A condição foi provada com o hook em subprocesso, não numa sessão real do Claude Code. Bloqueia por ser defeito provado e contrariar o requisito declarado, não pela severidade.

Correção mínima: em `bases_dos_transcritos`, devolver só a base de sempre quando o valor não for absoluto, antes de resolver o caminho. Junto, um teste com o diretório atual inexistente e a variável ausente, vazia e relativa, e o mutante dessa guarda.

## Respostas do brief
- **Recusas preservadas:** com o diretório atual existente, sim: base e head deram o mesmo resultado para o transcript da pasta de sempre nos 15 valores comparados (ausente, vazio, relativos, com `..`, link, laço de links, inexistente, válido, raiz, barra dupla, longo, fora de UTF-8, com quebra de linha). Com ele inexistente, não (A1), nos cinco valores não absolutos.
- **Valor hostil:** fora de A1, nenhum abre passagem. Só o valor absoluto, sem link nem `..`, acrescenta base, e o único efeito visto foi passar a recusar o que antes era dúvida.
- **Pasta gravável pelo vigiado:** a base de sempre não sai da lista e o arquivo lido vem do evento, não da variável. Sob a pasta nova valem as mesmas exigências de sessão, agente, nível e link (`hooks/segundo_plano.py:52-64`).

## Provas
- CI do head: suíte (10 partes), mutação das três specs do diff, instalação e catraca verdes no PR 1728; pendente só a `bateria`, que espera parecer.
- `tests/test_hook_segundo_plano.py` rodado no clone: 44 testes verdes; nenhum cobre a condição de A1.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do diff e comparação local da base com o head em pastas temporárias; não houve sessão real com a variável.
