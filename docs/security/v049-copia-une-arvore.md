---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-une-arvore
commit: fc21b0c3280bad58b51bffe3e89e862213870e7e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049, E1.4249 (PR 1895)

Aprovado, sem achado. A união de blocos não muda byte da cópia nem do repositório principal, não segue link e, se falha ou morre no meio, a cópia fica íntegra.

Gatilhos: nenhum da `R-SEGURANCA`; revisado a pedido, por mexer na ferramenta que cria as cópias (`bin/forge-copia`).

- ci: fc21b0c3280bad58b51bffe3e89e862213870e7e verde

## Achados

## Sondas

## Respostas às perguntas
1. **Só a cópia nova é destino?** Sim. O único pedido ao kernel é o `FIDEDUPERANGE` (`bin/forge-copia:755`), com a cópia no campo de destino. O kernel compara os trechos e só une os iguais. Não há outro caminho que copie.
2. **A principal é aberta só para leitura?** Sim, e a cópia também: pastas por `SEM_LINK` (`:775`, `:797`) e arquivos por `abrir_regular` (`:801`), sem opção de escrita. A fonte sai da pasta corrente e do código (`:732`), nunca do `--origem`.
3. **Arquivo que muda no meio:** a comparação é do kernel, na hora da união. Com a fonte alternando entre igual e diferente durante 15 passadas, encolhida ou trocada logo antes da chamada, a cópia não mudou.
4. **Link:** cada nível é aberto pela pasta de cima, sem seguir link. O tipo é conferido antes de abrir e de novo depois de aberto. Link e pipe são pulados, também quando trocados entre a conferência e a abertura.
5. **Dono e permissão:** o programa não chama nada que os altere. Na sonda, modo, dono, inode, número de links e datas de modificação ficaram iguais nos dois lados.
6. **A cópia ganha acesso a algo que não teria?** Não. Só se une o que ela já tem, byte a byte igual, e a escrita posterior separa o bloco nos dois sentidos. O programa não mostra nome nem conteúdo de arquivo, só totais. `.git`, `.env*` e `.lixo` não são abertos (`:729`).
7. **Falha no meio:** a união começa depois de a cópia estar pronta (`:2674`). Erro num arquivo pula só ele, e teto ou falta de suporte encerra com um aviso. Morta por sinal depois da quinta chamada, os dois lados ficaram com o mesmo sha256.

## Há afrouxamento real de controle?
**afrouxamento real: não.** O diff de código só acrescenta: nenhuma recusa, conferência de destino, limite de disco ou código de saída do `clone` mudou. No teste já existente, `tests/test_testes_tocados.py` ganha um módulo na lista esperada e nenhuma asserção sai. O texto do PR está certo nesse ponto.

## Provas
- Sondas com a chamada real ao kernel (não a simulada dos testes), em pastas descartáveis:

| Sonda | Resultado |
|---|---|
| Arquivos iguais, um `0444` e um com 1 byte diferente | 2 unidos, o diferente ficou como estava; conteúdo e metadados iguais nos dois lados |
| Escrita na cópia e na fonte depois da união | cada lado só viu a própria escrita |
| Fonte alternando durante 15 passadas (19.992 voltas do escritor) | de 0 a 6 arquivos unidos por passada; cópia sempre igual |
| Morte por sinal depois da quinta chamada | cópia e fonte iguais |
| Fonte encolhida ou trocada logo antes da chamada | cópia igual |
| Fonte que é link | não seguida; cópia igual |

- `tests.test_forge_copia_unir`: 34 testes, `OK`, na cópia de revisão.
- Suíte e mutação das cinco specs do diff: verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito.

Não verificado aqui:
- **Tamanho abaixo de 50 MB:** não medi. O número (45,3 MB) é da rodada única colada no PR.
- **Donos diferentes nos dois lados e usuário que não é administrador:** o ambiente não deixou trocar o dono, e as sondas rodaram como administrador.
- **Outros sistemas de arquivos:** as sondas rodaram numa camada sobre xfs; btrfs não foi testado.

Varreduras de segredo, análise estática e workflow não estão no PATH: lacuna registrada. O diff não toca workflow nem dependência.
