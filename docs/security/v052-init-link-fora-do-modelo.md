---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-init-link-fora-do-modelo
commit: 7641a410b35d302b457e74b36b6968fd3de94550
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Segurança: v052, forge-init recusa link nos arquivos gravados fora do modelo (E900.121, PR 1750)

Gatilhos: nenhum da lista; parecer pedido pelo brief (gravação de arquivo num projeto que veio de fora).

## Achados

## Sondas

## Parecer
**Aprovado.** Os oito casos do estudo param antes da primeira gravação, e a correção só acrescenta recusas.

afrouxamento real: não. O diff do programa só soma chamadas a `recusar_link` (`bin/forge-init:186-194`); nenhuma recusa da develop saiu nem mudou de alcance.

- ci: 7641a410b35d302b457e74b36b6968fd3de94550 verde

### 1. Os casos C1 a C8 param antes de qualquer mudança?
Sim. As chamadas ficam antes do laço que grava (`bin/forge-init:197`), e até ali o programa só lê.

| Casos | Guarda | Resultado |
|---|---|---|
| C1, C2 (arquivo de ignorar) | `bin/forge-init:193` | código 2, nada mudou; com `--sem-versionar` o arquivo não é gravado e segue aceito |
| C3, C4 (arquivo de versão) | `bin/forge-init:188` | código 2, nada mudou, nos quatro modos |
| C5, C7 (pasta de estado) | `bin/forge-init:189` | código 2, nada mudou, nos quatro modos |
| C6, C8 (config) | `bin/forge-init:191` | código 2, nada mudou, com `--sem-versionar`; com `--forcar` o laço do modelo já recusava |

Os quatro modos são: sem opção, `--forcar`, `--sem-versionar` e os dois juntos.

### 2. A lista de caminhos dentro do projeto está completa?
Sim, por leitura de cada gravação do programa: os arquivos do modelo, as duas configurações do assistente, a config, os quatro arquivos da pasta de estado, o de versão e o de ignorar passam por `recusar_link`, que confere também cada pasta acima do arquivo. O que é gravado dentro de `.git` não chega por `git clone` e ficou fora de propósito (C9 e C10 do estudo). O limite do que este PR cobre está no relatório da etapa.

### 3. O que segue aceito grava algo fora?
Não. Arquivo por link dentro da pasta de estado é mantido sem gravação (`bin/forge-init:252-255`), pendurado ou não. O arquivo de ignorar por link com `--sem-versionar` não é tocado. A config por link, sem as duas opções, também só é mantida.

### 4. Algo que a develop recusava passou a ser aceito?
Não. Em toda combinação sondada que o head aceita, a develop também aceitava, com o mesmo resultado.

## Provas e limites
- **Sonda própria:** 109 combinações de caminho, tipo de alvo e modo, em projeto de brinquedo trazido por `git clone` local. Nenhuma mudou o alvo de fora, e nenhuma recusa mudou o projeto.
- **Fora da sonda, vistos por leitura:** três dos quatro arquivos da pasta de estado, a pasta e o arquivo de configuração do assistente, os documentos do modelo e, no arquivo dentro da pasta de estado, parte do alvo pendurado. A sonda foi cortada por carga da máquina.
- **Projeto anterior ao `.forge/`:** coberto pelo teste do autor, não pela minha sonda.
- **Testes novos do diff:** 6 rodados aqui, verdes.
- **Suíte e mutação:** só no CI; as dez partes da suíte e a perna de mutação desta spec estão verdes no commit revisado.
- **Conferência e gravação são passos separados:** quem já grava no projeto durante a execução poderia trocar o caminho no meio. Exige acesso local à conta, que já dá o mesmo ganho; não é achado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do código, git e sonda local. Nenhuma varredura de segredo rodada aqui; vale a do CI.
