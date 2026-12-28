---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-une-base
commit: ca6c9f3866fb77641608a173f52a4870b4a55b8a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049, E1.4281 (PR 1903)

Aprovado, sem achado. Com a cópia `base` na frente, as defesas U1 a U7 continuam valendo, e nada escreve nela, na cópia nova nem no repositório principal.

Gatilhos: nenhum da `R-SEGURANCA`; revisado a pedido, por mexer na ferramenta que cria as cópias (`bin/forge-copia`).

- ci: ca6c9f3866fb77641608a173f52a4870b4a55b8a verde

## Achados

## Sondas

## Defesas com a base na frente

| Defesa | Evidência em `bin/forge-copia` | Resultado |
|---|---|---|
| U1 link e arquivo especial | `:751` e `:803` (raiz da base), `:827`, `:828` e `:831` (cada item) | base que é link fica fora; link ou pipe dentro dela é pulado |
| U2 só a chamada que compara | `:782` | única chamada feita; quem compara é o kernel |
| U3 conteúdo igual | sem escrita no caminho da união | sha256 igual nos três lados |
| U4 só leitura | `:803`, `:827` e `:831` | nenhuma das 30 aberturas da sonda pediu escrita, criação ou corte |
| U5 fonte sai do código | `:750` | nem argumento nem `--origem` a escolhem; `.git`, `.env*` e `.lixo` seguem fora |
| U6 tetos | `:812`, `:853` e `:857` | tempo e entradas são um só para as duas fontes |
| U7 falha só avisa | `:857` a `:861` | o aviso da base não se perde quando o principal termina |

- **Dono:** o programa não confere o dono da base, como já não conferia o do principal. Não vejo ataque nisso: ela só é lida, só bloco idêntico é unido, e escrever nela depois não chega à cópia.
- **Troca no meio:** a base trocada por link depois da conferência não abre; a passada avisa e segue com o principal.
- **Base estragada:** sem `.git`, com ele por link, em forma de arquivo ou apontando para outro repositório, ela não é usada, e uma linha diz por quê.
- **Arquivo que não volta ao principal** (`:820`): o pulo depende do inode e do dispositivo, e só entra na lista o que foi unido por inteiro. Um engano ali custaria disco, não conteúdo.

## A base muda?
Não. Conteúdo, modo, dono, inode, número de links e datas de modificação e de mudança de estado ficaram iguais na sonda. A data de acesso não foi medida.

## Há afrouxamento real de controle?
**afrouxamento real: não.** O diff acrescenta uma fonte de leitura e soma os tetos das duas. Nenhuma recusa, conferência de destino, limite de disco ou código de saída mudou. Nos testes que já existiam nenhuma asserção saiu, e os dois mutantes do corte anterior só tiveram o trecho realinhado.

## Provas
- Sondas com a chamada real ao kernel, em pastas descartáveis, chamando as funções da união direto:

| Sonda | Resultado |
|---|---|
| Base com arquivos iguais, um deles `0444`, e um diferente | só o diferente foi ao principal; metadados iguais nos três lados |
| Escrita na cópia e na base depois da união | cada lado só viu a própria escrita |
| Base por link, ausente, em forma de arquivo, e com `.git` por link, em arquivo ou de outro repositório | base não usada, com a linha do motivo |
| Pasta ou arquivo da base que é link, e pipe no lugar de arquivo | não seguidos |
| Raiz da base trocada por link logo depois da conferência | não seguida; aviso e principal |
| Arquivo da base trocado por link ou pipe, encolhido ou apagado antes de abrir | cópia igual; o item vira aviso e vem do principal |
| Escritor mudando a base durante 12 passadas (10.598 voltas) | cópia e principal iguais |
| Morte por sinal na terceira chamada | os três lados iguais |

- `tests.test_forge_copia_unir`: 70 testes, `OK`, na cópia de revisão; é ele que cobre a base sem `.git`.
- Suíte e mutação das duas specs do diff: verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito.

Não verificado aqui:
- **Base de outro dono e usuário que não é administrador:** o ambiente não deixou trocar o dono; a conclusão sobre dono vem da leitura do código.
- **`clone` inteiro com a chamada real:** as sondas chamaram as funções da união; o `clone` foi coberto pelos testes.
- **Medida de disco (12,6 MB):** não refiz; é da rodada única colada no PR.
- **Outros sistemas de arquivos:** as sondas rodaram numa camada sobre xfs; btrfs não foi testado.

`gitleaks`, `semgrep` e `zizmor` não estão no PATH: lacuna registrada. O diff não toca workflow nem dependência.
