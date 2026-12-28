---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-import-da-copia
commit: 3b0983b3bb2c070d9910f174700bd6355cf72f95
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049, PR 1899 (E1.4244), etapa E1.4255

- ci: 3b0983b3bb2c070d9910f174700bd6355cf72f95 verde

afrouxamento real: não. O diff só tira uma pasta do caminho de import do executor; nenhum veredito, código de saída ou guarda fica mais fraco. Na sonda, nenhum caso reprovado passou a aceito por ler o original.

## Gatilhos
Gatilhos: nenhum

O diff não toca `hooks/`, `.githooks/`, `docs/regras/`, `.github/`, `tests/catraca.py` nem `tests/config.json`; o parecer foi pedido pelo brief.

## Parecer
Aprovado, sem achados.

**O que mudou.** O executor tira do caminho de import a pasta do script original, em qualquer posição, comparando o caminho resolvido (`bin/forge-mutante:308`), antes de carregar os testes. Os dois módulos que a ferramenta usa já vêm pelo caminho do arquivo e não ficam registrados por nome.

**Outra forma de ler o original (base contra head, repositório de brinquedo):**

| Caminho | Base | Head |
|---|---|---|
| import por nome, com a pasta da cópia no fim do caminho | sobreviveu | morreu |
| variável de caminho de import: absoluta, relativa, com `..` e barra final | sobreviveu | morreu |
| a mesma variável, por link | não medido | morreu (teste novo) |
| pacote a partir da raiz original | morreu | morreu |
| módulo já carregado de dentro do original | sem veredito | nenhum; morreu |
| processo filho, sem a variável | morreu | morreu |
| processo filho que roda o arquivo da cópia, com a variável no original | morreu | morreu |
| processo filho com código em linha, com a variável no original | sobreviveu | sobreviveu |

**O caso que resta é explorável?** Não. O filho herda a variável do ambiente (`bin/forge-mutante:346`), que o executor não limpa. Só acontece se quem roda a ferramenta apontar a variável para o repositório original, e nenhum workflow, hook ou script do repositório a define. O erro cai para o lado seguro: o controle e o mutante leem o mesmo código sem a troca, e o resultado é "sobreviveu", que reprova com saída 1. Ler o original não fabrica "morreu". É anterior ao diff e fica como limite, sem pedido de mudança; por ele, o "nunca" do fragmento de changelog vale para o import no processo do executor, não para esse filho.

**A prova da suíte e os hooks foram tocados?** Não. São cinco arquivos: a ferramenta, o fragmento, a spec, o teste novo e uma linha de `tests/test_testes_tocados.py`, que só acrescenta o módulo novo à lista esperada. Nenhum teste foi removido, pulado ou enfraquecido. A recusa do hook ao autor não deixa rastro no git; o que confirmo é que o conteúdo enviado não traz contorno.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Executei os três testes de `tests/test_mutante_import_da_copia.py` (OK) e a sonda da tabela, fora do repositório. Os dois mutantes de `tests/mutantes/v049-mutante-import-da-copia.json` morreram no job de mutação do CI, conforme o registro dele; a suíte também é a do CI. Não rodei varredura de segredos; li o diff à mão e não há segredo. Medido só em Linux.
